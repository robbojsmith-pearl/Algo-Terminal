# QuantAlpha OMS - Complete System Workflow

## System Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                    QUANTALPHA OMS SYSTEM                                        │
│                                         Version 0.1.17.5                                       │
└─────────────────────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                        USER INTERFACE                                          │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐    │
│  │   PyQt6 GUI     │    │  Splash Screen  │    │ Manual Controls │    │ Real-time       │    │
│  │   (gui.py)      │    │ (splash_screen) │    │ & Monitoring    │    │ Status Display  │    │
│  └─────────────────┘    └─────────────────┘    └─────────────────┘    └─────────────────┘    │
└─────────────────────────────────────────────────────────────────────────────────────────────────┘
                                        │
                                        ▼
┌─────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                    MAIN OMS CONTROLLER                                         │
│  ┌─────────────────────────────────────────────────────────────────────────────────────────┐    │
│  │                              OMS Class (oms.py)                                        │    │
│  │  • Orchestrates entire system                                                          │    │
│  │  • Manages broker connections                                                          │    │
│  │  • Coordinates order processing                                                        │    │
│  │  • Handles reporting & notifications                                                  │    │
│  │  • Monitors system health                                                              │    │
│  └─────────────────────────────────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────────────────────────────────┘
                                        │
                    ┌───────────────────┼───────────────────┐
                    ▼                   ▼                   ▼
┌─────────────────────────┐ ┌─────────────────────────┐ ┌─────────────────────────┐
│    CONFIGURATION        │ │      BROKER LAYER        │ │     ORDER PROCESSING     │
│                         │ │                         │ │                         │
│ ┌─────────────────────┐ │ │ ┌─────────────────────┐ │ │ ┌─────────────────────┐ │
│ │ Config Manager      │ │ │ │ BrokerApp            │ │ │ │ File Watcher         │ │
│ │ (config/manager.py) │ │ │ │ (broker/broker.py)  │ │ │ │ (orders/file_handler)│ │
│ └─────────────────────┘ │ │ └─────────────────────┘ │ │ └─────────────────────┘ │
│                         │ │           │             │ │           │             │
│ ┌─────────────────────┐ │ │           ▼             │ │           ▼             │
│ │ Global Settings     │ │ │ ┌─────────────────────┐ │ │ ┌─────────────────────┐ │
│ │ (globals/config.py) │ │ │ │ IB_API Interface    │ │ │ │ Order Processor     │ │
│ └─────────────────────┘ │ │ │ (ib_api/interface)  │ │ │ │ (orders/processor)  │ │
│                         │ │ └─────────────────────┘ │ │ └─────────────────────┘ │
│ ┌─────────────────────┐ │ │           │             │ │           │             │
│ │ Account Definitions │ │ │           ▼             │ │           ▼             │
│ │ (account/account.py)│ │ │ ┌─────────────────────┐ │ │ ┌─────────────────────┐ │
│ └─────────────────────┘ │ │ │ Interactive Brokers│ │ │ │ Order Scheduler     │ │
│                         │ │ │ API (ibapi)         │ │ │ │ (orders/scheduler)  │ │
│ ┌─────────────────────┐ │ │ └─────────────────────┘ │ │ └─────────────────────┘ │
│ │ Strategy Definitions│ │ │                         │ │                         │
│ │ (trades/strategy)   │ │ │ ┌─────────────────────┐ │ │ ┌─────────────────────┐ │
│ └─────────────────────┘ │ │ │ Connection Manager  │ │ │ │ Raw Orders          │ │
│                         │ │ │ (broker/connection) │ │ │ │ (orders/raw_orders) │ │
│ ┌─────────────────────┐ │ │ └─────────────────────┘ │ │ └─────────────────────┘ │
│ │ Market Definitions  │ │ │                         │ │                         │
│ │ (markets/markets.py)│ │ │ ┌─────────────────────┐ │ │ ┌─────────────────────┐ │
│ └─────────────────────┘ │ │ │ Multiple Accounts   │ │ │ │ Order Validation    │ │
│                         │ │ │ Support             │ │ │ │ & Risk Checks       │ │
│ ┌─────────────────────┐ │ │ └─────────────────────┘ │ │ └─────────────────────┘ │
│ │ Email Manager       │ │ │                         │ │                         │
│ │ (globals/email)     │ │ │ ┌─────────────────────┐ │ │ ┌─────────────────────┐ │
│ └─────────────────────┘ │ │ │ Real-time Data      │ │ │ │ Order Execution     │ │
│                         │ │ │ Updates             │ │ │ │ Management          │ │
│ ┌─────────────────────┐ │ │ └─────────────────────┘ │ │ └─────────────────────┘ │
│ │ Signal Manager      │ │ │                         │ │                         │
│ │ (globals/signals)   │ │ │ ┌─────────────────────┐ │ │ ┌─────────────────────┐ │
│ └─────────────────────┘ │ │ │ Error Handling      │ │ │ │ Trade Register      │ │
│                         │ │ └─────────────────────┘ │ │ │ (trades/trades.py)  │ │
│ ┌─────────────────────┐ │ │                         │ │ └─────────────────────┘ │
│ │ Logging System      │ │ │ ┌─────────────────────┐ │ │                         │
│ │ (globals/log_setup) │ │ │ │ Position Management│ │ │ ┌─────────────────────┐ │
│ └─────────────────────┘ │ │ │ (account/positions) │ │ │ │ Trade History       │ │
│                         │ │ └─────────────────────┘ │ │ │ Tracking            │ │
│ ┌─────────────────────┐ │ │                         │ │ └─────────────────────┘ │
│ │ File Path Manager   │ │ │ ┌─────────────────────┐ │ │                         │
│ │ (globals/addresses) │ │ │ │ Account Monitoring  │ │ │ ┌─────────────────────┐ │
│ └─────────────────────┘ │ │ │ (account/nav_monitor)│ │ │ │ Performance         │ │
│                         │ │ └─────────────────────┘ │ │ │ Calculation         │ │
│                         │ │                         │ │ └─────────────────────┘ │
└─────────────────────────┘ └─────────────────────────┘ └─────────────────────────┘
                                        │
                                        ▼
┌─────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                    DATA STORAGE LAYER                                          │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐    │
│  │ Order Files     │    │ Trade Registers │    │ Configuration   │    │ Log Files       │    │
│  │ (CSV Format)    │    │ (Pickle Files)  │    │ (Excel Files)   │    │ (Text + Email)  │    │
│  └─────────────────┘    └─────────────────┘    └─────────────────┘    └─────────────────┘    │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐    │
│  │ Performance     │    │ Daily Reports   │    │ Trade History   │    │ Backup Files    │    │
│  │ Data (Excel)    │    │ (Excel/CSV)     │    │ Exports         │    │ (Archives)      │    │
│  └─────────────────┘    └─────────────────┘    └─────────────────┘    └─────────────────┘    │
└─────────────────────────────────────────────────────────────────────────────────────────────────┘
                                        │
                                        ▼
┌─────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                    EXTERNAL SYSTEMS                                            │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐    │
│  │ Interactive     │    │ Email Servers   │    │ File System     │    │ Market Data     │    │
│  │ Brokers API     │    │ (SMTP)          │    │ (Windows)       │    │ Providers       │    │
│  │ (TWS/IB Gateway)│    │                 │    │                 │    │ (Real-time)     │    │
│  └─────────────────┘    └─────────────────┘    └─────────────────┘    └─────────────────┘    │
└─────────────────────────────────────────────────────────────────────────────────────────────────┘
```

## Detailed Workflow Process

### 1. SYSTEM INITIALIZATION
```
STARTUP SEQUENCE:
┌─────────────────┐
│ Application     │
│ Launch          │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐
│ Load Config     │
│ Files           │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐
│ Initialize      │
│ Broker          │
│ Connections     │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐
│ Start GUI       │
│ & Monitoring    │
└─────────────────┘
```

### 2. ORDER PROCESSING WORKFLOW
```
ORDER FILE MONITORING:
┌─────────────────┐
│ File Watcher    │
│ Monitors CSV    │
│ Files           │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐
│ Validate File   │
│ Format & Data   │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐
│ Parse Orders    │
│ into RawOrder   │
│ Objects         │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐
│ Process Orders  │
│ • Validate      │
│ • Allocate      │
│ • Risk Check    │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐
│ Schedule Orders │
│ for Execution   │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐
│ Execute Orders  │
│ via IB API      │
└─────────────────┘
```

### 3. ACCOUNT MANAGEMENT WORKFLOW
```
ACCOUNT MONITORING:
┌─────────────────┐
│ NAV Monitor     │
│ (Every 30 min)  │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐
│ Request Account │
│ Values from IB  │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐
│ Calculate       │
│ Performance     │
│ Metrics         │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐
│ Update NAV      │
│ Files           │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐
│ Generate        │
│ Performance     │
│ Reports         │
└─────────────────┘
```

### 4. BROKER INTERACTION WORKFLOW
```
BROKER COMMUNICATION:
┌─────────────────┐
│ OMS Controller  │
│ Initiates       │
│ Broker Calls    │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐
│ BrokerApp       │
│ Validates        │
│ & Formats       │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐
│ IB_API          │
│ Interface       │
│ Translates      │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐
│ Interactive     │
│ Brokers API     │
│ (TWS/IB Gateway)│
└─────────┬───────┘
          │
          ▼
┌─────────────────┐
│ Response        │
│ Processing      │
│ & Callbacks     │
└─────────────────┘
```

### 5. REPORTING WORKFLOW
```
REPORT GENERATION:
┌─────────────────┐
│ Scheduled       │
│ Report Trigger  │
│ (Daily/Manual)  │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐
│ Collect Data    │
│ from All        │
│ Sources         │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐
│ Generate        │
│ Reports         │
│ • Daily Report  │
│ • Trade History │
│ • Performance   │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐
│ Export to       │
│ Excel/CSV       │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐
│ Send Email      │
│ Notifications   │
└─────────────────┘
```

## Data Flow Diagram

```
INPUT DATA FLOW:
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ CSV Order Files  │───▶│ File Watcher    │───▶│ Order Processor │
│ (External)       │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────┬───────┘
                                                       │
┌─────────────────┐    ┌─────────────────┐            ▼
│ Excel Config    │───▶│ Config Manager  │    ┌─────────────────┐
│ Files           │    │                 │    │ Trade Register  │
└─────────────────┘    └─────────────────┘    │                 │
                                              └─────────┬───────┘
                                                        │
OUTPUT DATA FLOW:                                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ Excel Reports   │◀───│ Report Generator │◀───│ Performance    │
│                 │    │                 │    │ Data           │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                                        │
┌─────────────────┐    ┌─────────────────┐            ▼
│ Email           │◀───│ Email Manager   │◀───┌─────────────────┐
│ Notifications   │    │                 │    │ Log Files       │
└─────────────────┘    └─────────────────┘    │                 │
                                              └─────────────────┘
```

## Key System Interactions

### 1. **Order Processing Pipeline**
- **File Monitoring**: Continuous monitoring of CSV order files
- **Validation**: Multi-level validation (format, data integrity, risk checks)
- **Allocation**: Strategy-based allocation across multiple accounts
- **Execution**: Automated order placement through IB API
- **Tracking**: Real-time order status monitoring

### 2. **Account Management**
- **Multi-Account Support**: Handles Fund Advisory, Managed, and Trading accounts
- **Real-Time Monitoring**: NAV updates every 30 minutes
- **Performance Tracking**: Daily, monthly, yearly performance calculations
- **Risk Management**: Position limits and margin monitoring

### 3. **Broker Integration**
- **API Communication**: Direct integration with Interactive Brokers API
- **Connection Management**: Automatic reconnection and error handling
- **Data Synchronization**: Real-time account and position updates
- **Order Management**: Order placement, modification, and cancellation

### 4. **Reporting & Monitoring**
- **Automated Reports**: Daily performance and trade reports
- **Email Notifications**: Configurable alerts and status updates
- **Data Export**: Excel and CSV export capabilities
- **Performance Analytics**: Comprehensive performance tracking

### 5. **Error Handling & Logging**
- **Comprehensive Logging**: Multi-level logging with email notifications
- **Error Recovery**: Automatic error handling and system recovery
- **Audit Trail**: Complete transaction and system activity logging
- **Monitoring**: Real-time system health monitoring

## System States & Transitions

```
SYSTEM STATES:
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ INITIALIZING    │───▶│ RUNNING         │───▶│ ERROR STATE     │
│                 │    │                 │    │                 │
│ • Load Config   │    │ • Process Orders│    │ • Error Handling│
│ • Connect APIs  │    │ • Monitor NAV   │    │ • Recovery      │
│ • Start GUI     │    │ • Generate Rpts│    │ • Notifications │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         ▲                       │                       │
         │                       ▼                       │
         │              ┌─────────────────┐             │
         │              │ MAINTENANCE     │             │
         │              │                 │             │
         └──────────────│ • Config Update │◀────────────┘
                        │ • System Reset  │
                        │ • Data Cleanup  │
                        └─────────────────┘
```

This comprehensive workflow shows how the QuantAlpha OMS system operates as a complete algorithmic trading solution, managing everything from order input to execution, monitoring, and reporting.
