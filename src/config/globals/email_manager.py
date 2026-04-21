import threading
import traceback
from datetime import datetime, timedelta
import ssl
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email.header import Header
from email import encoders
from src.config.globals.log_setup import LOG
from src.config.globals.signals import SIGNALS
import os
from os.path import basename
import sys
from threading import Lock
import time as sleeper


class EmailHandler:

    # manages a queue of emails.
    # emails are added to the queue as [subject, body, attachments]
    # attachments are currently ignored

    def __init__(self, smtp_server, smtp_port, smtp_user, smtp_password, from_email, to_emails):
        # Use config-provided values only (no environment overrides)
        self.smtp_server = smtp_server
        self.smtp_port = int(smtp_port or 0)
        self.smtp_user = smtp_user
        self.smtp_password = smtp_password
        self.from_email = from_email
        if isinstance(to_emails, str):
            to_emails = [to_emails]
        self.to_emails = [e.strip() for e in to_emails if e]
        self.email_queue = []
        self.keep_alive = True
        self.last_emit_time = datetime.now()
        self._stop_signal = False
        self.email_lock = Lock()
        self.consecutive_errors = 0  # Track consecutive errors for backoff
        self.max_consecutive_errors = 5  # Stop after 5 consecutive errors
        self.email_disabled = False  # Allow disabling email after repeated failures
        emailer_thread = threading.Thread(target=self.manage_logger_queue, name='Emailing Thread', daemon=False)
        emailer_thread.start()

    def send_email(self, subject, body, text_type, attachments_file_paths: list = None):

        assert text_type in ['html', 'plain']
        
        # Check if email is disabled due to repeated failures
        if self.email_disabled:
            return  # Silently skip email sending if disabled
        
        # Check if SMTP is not configured
        if not self.smtp_server or not self.smtp_port or not self.to_emails or self.to_emails == ['']:
            return  # Silently skip if SMTP not configured

        if attachments_file_paths is None:
            attachments_file_paths = []

        success, wait = False, 0
        while not success and not self.stop_signal():

            self.wait(wait)
            wait = min(wait + 1, 10)

            try:
                with self.email_lock:
                    # send email to all config recipients
                    for recipient in self.to_emails:

                        # set up email
                        msg = MIMEMultipart()
                        msg['From'] = f'Algo Terminal<{self.from_email}>'
                        msg['To'] = recipient
                        msg['Subject'] = str(Header(subject, 'utf-8'))
                        msg.attach(MIMEText(body, text_type, 'utf-8')) 

                        # add attachments
                        if attachments_file_paths:
                            for attachment_file_path in attachments_file_paths:
                                if isinstance(attachment_file_path, str) and os.path.isfile(attachment_file_path):
                                    try:
                                        ext = attachment_file_path.split('.')[-1]
                                        mime_type = ('application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
                                                     if ext in ['xls', 'xlsx']
                                                     else 'application/octet-stream')
                                        with open(attachment_file_path, "rb") as file:
                                            attached_file = MIMEBase(*mime_type.split('/'))
                                            attached_file.set_payload(file.read())
                                        encoders.encode_base64(attached_file)
                                        attached_file.add_header('Content-Disposition', 'attachment',
                                                                 filename=os.path.basename(attachment_file_path))
                                        msg.attach(attached_file)
                                    except Exception as e:
                                        pass

                        # send email
                        LOG.debug(f'Connecting to SMTP server {self.smtp_server}:{self.smtp_port}')
                        context = ssl.create_default_context()
                        use_ssl = (str(self.smtp_port) == '465')
                        if use_ssl:
                            with smtplib.SMTP_SSL(self.smtp_server, self.smtp_port or 465, timeout=60, context=context) as server:
                                LOG.debug(f'Logging in as {self.smtp_user}')
                                server.login(self.smtp_user, self.smtp_password)
                                LOG.debug(f'Sending email to {recipient}...')
                                server.sendmail(self.from_email, recipient, msg.as_string())
                                LOG.debug(f'Email sent successfully to {recipient}')
                        else:
                            # Try STARTTLS if the server advertises it; otherwise fall back to plain SMTP
                            with smtplib.SMTP(self.smtp_server, self.smtp_port or 587, timeout=60) as server:
                                server.ehlo()
                                try:
                                    if server.has_extn('starttls'):
                                        LOG.debug('Server supports STARTTLS. Initiating TLS...')
                                        server.starttls(context=context)
                                        server.ehlo()
                                    else:
                                        LOG.debug('Server does not advertise STARTTLS. Proceeding without TLS.')
                                except Exception as tls_err:
                                    LOG.warning(f'STARTTLS failed: {tls_err}. Retrying without TLS...')
                                    # Reconnect without TLS
                                    try:
                                        server.quit()
                                    except Exception:
                                        pass
                                    with smtplib.SMTP(self.smtp_server, self.smtp_port or 587, timeout=60) as server_no_tls:
                                        server_no_tls.ehlo()
                                        LOG.debug(f'Logging in as {self.smtp_user}')
                                        server_no_tls.login(self.smtp_user, self.smtp_password)
                                        LOG.debug(f'Sending email to {recipient}...')
                                        server_no_tls.sendmail(self.from_email, recipient, msg.as_string())
                                        LOG.debug(f'Email sent successfully to {recipient}')
                                        # Move to next recipient
                                        continue

                                LOG.debug(f'Logging in as {self.smtp_user}')
                                server.login(self.smtp_user, self.smtp_password)
                                LOG.debug(f'Sending email to {recipient}...')
                                server.sendmail(self.from_email, recipient, msg.as_string())
                                LOG.debug(f'Email sent successfully to {recipient}')

                        # insert delay to avoid triggering spam filters
                        if len(self.to_emails) > 1:
                            self.wait(2)
                    success = True
                    # Reset error counter on successful send
                    self.consecutive_errors = 0

                    self.wait(2)  # allow 2 seconds between sending emails, to avoid triggering spam filters

            except smtplib.SMTPDataError as e:
                self.consecutive_errors += 1
                if vars(e)['smtp_code'] == 554:
                    if wait >= 0:
                        backoff_time = min(60 * (2 ** min(self.consecutive_errors, 5)), 300)
                        LOG.warning(f'Email server rejected message (attempt {self.consecutive_errors}/{self.max_consecutive_errors}). '
                                   f'Will retry after {backoff_time}s.')
                        self.wait(backoff_time)
                    else:
                        self.wait(10)
                else:
                    self.handle_exception(e, vars(e)['smtp_error'])

            except (smtplib.SMTPServerDisconnected, ConnectionRefusedError, OSError, TimeoutError) as e:
                self.consecutive_errors += 1
                
                if self.consecutive_errors >= self.max_consecutive_errors:
                    # Too many failures - disable email permanently for this session
                    self.email_disabled = True
                    error_msg = str(e.args[0]) if e.args else str(e)
                    LOG.error(f'Email permanently disabled after {self.max_consecutive_errors} failed attempts. '
                             f'SMTP server {self.smtp_server}:{self.smtp_port} is unreachable. '
                             f'Error: {error_msg}. Email notifications will be skipped for this session.')
                    SIGNALS.exception.emit((2,
                                           f'Email service unavailable: Cannot connect to {self.smtp_server}:{self.smtp_port}. '
                                           f'Email notifications disabled. Check network/firewall settings.',
                                           False,
                                           traceback.format_exc()))
                    break
                
                if wait >= 0:
                    # Log warning but don't stop - retry later with exponential backoff
                    backoff_time = min(60 * (2 ** min(self.consecutive_errors, 5)), 300)  # Max 5 minutes
                    error_msg = str(e.args[0]) if e.args else str(e)
                    LOG.warning(f'Email connection failed (attempt {self.consecutive_errors}/{self.max_consecutive_errors}). '
                             f'SMTP server: {self.smtp_server}:{self.smtp_port}. '
                             f'Error: {error_msg}. Will retry after {backoff_time}s.')
                    self.wait(backoff_time)
                else:
                    self.wait(30)

            except smtplib.SMTPAuthenticationError as e:
                LOG.error(f'SMTP authentication failed for {self.smtp_user} at {self.smtp_server}:{self.smtp_port}. '
                          f'Check username/password configuration. Error: {e}')
                self.handle_exception(e, f'Authentication failed: {e}')

            except Exception as e:
                self.consecutive_errors += 1
                LOG.error(f'Unexpected email error (attempt {self.consecutive_errors}/{self.max_consecutive_errors}): '
                         f'{type(e).__name__}: {e.args[0] if e.args else str(e)}')
                # Don't break on first unhandled error, retry
                if self.consecutive_errors < self.max_consecutive_errors:
                    backoff_time = min(10 * (2 ** min(self.consecutive_errors, 5)), 60)
                    self.wait(backoff_time)
                else:
                    self.handle_exception(e, f'Unexpected error: {e}')


    def wait(self, seconds):
        for _ in range(seconds * 10):
            if self.keep_alive:
                sleeper.sleep(0.1)
            else:
                break

    def stop_signal(self):
        while self._stop_signal:
            self.wait(1)
        if not self.keep_alive:
            sys.exit()
        else:
            return False

    def handle_exception(self, exception, error_text, level=2):
        self.consecutive_errors += 1
        if self.consecutive_errors >= self.max_consecutive_errors:
            # Too many consecutive errors - disable email for this session
            self.email_disabled = True
            trace = traceback.format_exception(exception)
            SIGNALS.exception.emit((level,
                                    f'Email service disabled after {self.max_consecutive_errors} consecutive errors. '
                                    f'Email: {error_text}. Notifications disabled for this session.',
                                    False,
                                    trace))
            LOG.error(f'Email permanently disabled after {self.max_consecutive_errors} errors. '
                     f'Email notifications will be skipped for this session.')
        else:
            # Log error but continue trying
            LOG.warning(f'Email error ({self.consecutive_errors}/{self.max_consecutive_errors}): {error_text}. '
                       f'Will retry automatically.')

    def manage_logger_queue(self):

        # this manages the Logger message queue.
        # other individual messages can be sent directly using send_email

        self.last_emit_time = datetime.now()
        while self.keep_alive:
            try:
                # If email is disabled, clear queue and skip
                if self.email_disabled:
                    self.email_queue.clear()
                    self.wait(2)
                    continue
                
                while self.email_queue:

                    # collect log messages that are sent over a 3-second period
                    while datetime.now() < self.last_emit_time + timedelta(seconds=3):
                        self.wait(1)

                    # generate email subject and body from msg queue
                    if not self.email_queue and self.keep_alive:
                        # no log message
                        self.wait(1)
                        continue
                    elif len(self.email_queue) == 1:
                        # single log message
                        subject, email_body, attachments = self.email_queue.pop(0)
                    else:
                        # multiple log messages
                        email_body = ''
                        attachments = []
                        while self.email_queue:
                            next_msg = self.email_queue.pop(0)
                            email_body = email_body + str(next_msg[1]) + '\n'
                            if next_msg[2]:
                                attachments.append(next_msg[2])  # redundant, attachments aren't added to log messages
                        subject = 'Algo Terminal - Multiple Errors'

                    self.send_email(subject=subject, body=email_body, text_type='plain',
                                    attachments_file_paths=attachments)

                    self.last_emit_time = datetime.now()

            except Exception as e:
                self.handle_exception(e, e.args[0])

            self.wait(2)


# EMAIL_MANAGER variables are set during config
EMAIL_MANAGER = EmailHandler(smtp_server='', smtp_port='', smtp_user='', smtp_password='', from_email='', to_emails='')

# Attach EMAIL_MANAGER to custom SMTP handler if present, to avoid NoneType errors when emitting emails
try:
    from src.config.globals.log_setup import customSMTPHandler, LOG as _LOG
    for _h in _LOG.handlers:
        if isinstance(_h, customSMTPHandler):
            _h.email_notifier = EMAIL_MANAGER
            break
except Exception:
    pass