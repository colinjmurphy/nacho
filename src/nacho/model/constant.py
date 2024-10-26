from enum import IntEnum, StrEnum

RECORD_SIZE = 94
BLOCKING_FACTOR = 10
FORMAT_CODE = 1

PADDING_RECORD = b"9" * RECORD_SIZE


class RecordTypeCode(IntEnum):
    FILE_HEADER = 1  # File Header Record Format
    BATCH_HEADER = 5  # Company/Batch Header Record Format
    ENTRY_DETAIL = 6  # Entry Detail Record Format (Consumer and Corporate)
    ADDENDA = 7  # Addenda Record Formats
    BATCH_CONTROL = 8  # Company/Batch Control Record Format
    FILE_CONTROL = 9  # File Control Record Format


class AddendaTypeCode(IntEnum):
    POS_ENTRY = 2
    ADDENDA_RECORD = 5
    IAT_ENTRY_1 = 10
    IAT_ENTRY_2 = 11
    IAT_ENTRY_3 = 12
    IAT_ENTRY_4 = 13
    IAT_ENTRY_5 = 14
    IAT_ENTRY_6 = 15
    IAT_ENTRY_7 = 16
    IAT_ENTRY_REMITTANCE = 17
    IAT_ENTRY_FOREIGN_BANK = 18
    NOTIFICATION_OF_CHANGE = 98
    RETURN_ENTRY = 99


class StandardEntryClassCode(StrEnum):
    ACK = "ACK"  # ACH Payment Acknowledgment
    ADV = "ADV"  # Automated Accounting Advice
    ARC = "ARC"  # Accounts Receivable Entry
    ATX = "ATX"  # Financial EDI Acknowledgment
    BOC = "BOC"  # Back Office Conversion Entry
    CCD = "CCD"  # Corporate Credit or Debit Entry
    PPD = "PPD"  # Prearranged Payment and Deposit Entry
    CIE = "CIE"  # Customer Initiated Entry
    COR = "COR"  # Notification of Change or Refused Notification of Change
    CTX = "CTX"  # Corporate Trade Exchange
    DNE = "DNE"  # Death Notification Entry
    ENR = "ENR"  # Automated Enrollment Entry
    IAT = "IAT"  # International ACH Transaction
    POP = "POP"  # Point-of-Purchase Entry
    POS = "POS"  # Point-of-Sale Entry
    SHR = "SHR"  # Shared Network Transaction
    MTE = "MTE"  # Machine Transfer Entry
    RCK = "RCK"  # Re-presented Check Entry
    TEL = "TEL"  # Telephone-Initiated Entry
    TRC = "TRC"  # Check Truncation Entry
    TRX = "TRX"  # Check Truncation Entries Exchange
    WEB = "WEB"  # Internet-Initiated/Mobile Entry
    XCK = "XCK"  # Destroyed Check Entry


class ServiceClassCode(IntEnum):
    MIXED = 200  # ACH Entries Mixed Debits and Credits
    CREDITS_ONLY = 220  # ACH Credits Only
    DEBITS_ONLY = 225  # ACH Debits Only
    ADVICES = 280  # ACH Automated Accounting Advices


class CompanyEntryDescription(StrEnum):
    MICROENTRIES = "ACCTVERIFY"
    NONSETTLED = "NONSETTLED"
    RECLAIMED = "RECLAIM"
    RETRIES = "RETRY PYMT"
    RETURN_FEES = "RETURN FEE"
    REVERSALS = "REVERSAL"


class TransactionCode(IntEnum):
    # Demand Credit Records (for checking, NOW, and share draft accounts)
    DEMAND_CREDIT_RESERVED = 20
    DEMAND_CREDIT_RETURN = 21  # or Notification of Change, for original Transaction Code 22, 23, or 24
    DEMAND_CREDIT = 22
    DEMAND_CREDIT_PRENOTIFICATION = 23  # or Death Notification or Automated Enrollment Entry
    DEMAND_CREDIT_ZERO_DOLLAR = 24  # with remittance data (for CCD, CTX, and IAT Entries only);
    # Acknowledgment Entries (ACK and ATX Entries only);

    # Demand Debit Records (for checking, NOW, and share draft accounts)
    DEMAND_DEBIT_RESERVED = 25
    DEMAND_DEBIT_RETURN = 26  # or Notification of Change, for original Transaction Code 27, 28, or 29
    DEMAND_DEBIT = 27
    DEMAND_DEBIT_PRENOTIFICATION = 28  # Prenotification of Demand Debit
    DEMAND_DEBIT_ZERO_DOLLAR = 29  # Zero dollar with remittance data (for CCD, CTX, and IAT Entries only)

    # Savings Account Credit Records
    SAVINGS_ACCOUNT_CREDIT_RESERVED = 30
    SAVINGS_ACCOUNT_CREDIT_RETURN = 31  # or Notification of Change for original Transaction Code 32, 33, or 34
    SAVINGS_ACCOUNT_CREDIT = 32
    SAVINGS_ACCOUNT_CREDIT_PRENOTIFICATION = 33  # or Death Notification; Automated Enrollment Entry
    SAVINGS_ACCOUNT_CREDIT_ZERO_DOLLAR = 34  # with remittance data (for CCD, CTX, and IAT Entries only);
    # Acknowledgment Entries (ACK and ATX Entries only)

    # Savings Account Debit Records
    SAVINGS_ACCOUNT_DEBIT_RESERVED = 35
    SAVINGS_ACCOUNT_DEBIT_RETURN = 36  # or Notification of Change for original Transaction Code 37, 38, or 39
    SAVINGS_ACCOUNT_DEBIT = 37
    SAVINGS_ACCOUNT_DEBIT_PRENOTIFICATION = 38
    SAVINGS_ACCOUNT_DEBIT_ZERO_DOLLAR = 39  # with remittance data (for CCD, CTX, and IAT Entries only)

    # Financial Institution General Ledger Credit Records
    GENERAL_LEDGER_CREDIT_RETURN = 41  # or Notification of Change for original Transaction Code 42, 43, or 44
    GENERAL_LEDGER_CREDIT = 42
    GENERAL_LEDGER_CREDIT_PRENOTIFICATION = 43
    GENERAL_LEDGER_CREDIT_ZERO_DOLLAR = 44  # with remittance data (for CCD and CTX Entries only)

    # Financial Institution General Ledger Debit Records
    GENERAL_LEDGER_DEBIT_RETURN = 46  # or Notification of Change for original Transaction Code 47, 48, or 49
    GENERAL_LEDGER_DEBIT = 47
    GENERAL_LEDGER_DEBIT_PRENOTIFICATION = 48
    GENERAL_LEDGER_DEBIT_ZERO_DOLLAR = 49  # with remittance data (for CCD and CTX only)

    # Loan Account Credit Records
    LOAN_ACCOUNT_CREDIT_RETURN = 51  # or Notification of Change for original Transaction Code 52, 53, or 54
    LOAN_ACCOUNT_CREDIT = 52
    LOAN_ACCOUNT_CREDIT_PRENOTIFICATION = 53
    LOAN_ACCOUNT_CREDIT_ZERO_DOLLAR = 54  # with remittance data (for CCD and CTX Entries only)

    # Loan Account Debit Records (for Reversals Only)
    LOAN_ACCOUNT_DEBIT = 55  # (Reversals Only)
    LOAN_ACCOUNT_DEBIT_RETURN = 56  # or Notification of Change for original Transaction Code 55

    # Accounting Records (for use in ADV Files only) These Transaction Codes represent accounting Entries.
    ORIGINATED_ACH_DEBITS_CREDIT = 81
    ORIGINATED_ACH_CREDITS_DEBIT = 82
    RECEIVED_ACH_CREDITS_CREDIT = 83
    RECEIVED_ACH_DEBITS_DEBIT = 84
    REJECTED_ACH_CREDITS_CREDIT = 85
    REJECTED_ACH_DEBITS_DEBIT = 86
    SUMMARY_CREDIT = 87
    SUMMARY_DEBIT = 88


DEBIT_TRANSACTION_CODES = frozenset(
    {
        TransactionCode.DEMAND_DEBIT_RESERVED,
        TransactionCode.DEMAND_DEBIT_RETURN,
        TransactionCode.DEMAND_DEBIT,
        TransactionCode.DEMAND_DEBIT_PRENOTIFICATION,
        TransactionCode.DEMAND_DEBIT_ZERO_DOLLAR,
        TransactionCode.SAVINGS_ACCOUNT_DEBIT_RESERVED,
        TransactionCode.SAVINGS_ACCOUNT_DEBIT_RETURN,
        TransactionCode.SAVINGS_ACCOUNT_DEBIT,
        TransactionCode.SAVINGS_ACCOUNT_DEBIT_PRENOTIFICATION,
        TransactionCode.SAVINGS_ACCOUNT_DEBIT_ZERO_DOLLAR,
        TransactionCode.GENERAL_LEDGER_DEBIT_RETURN,
        TransactionCode.GENERAL_LEDGER_DEBIT,
        TransactionCode.GENERAL_LEDGER_DEBIT_PRENOTIFICATION,
        TransactionCode.GENERAL_LEDGER_DEBIT_ZERO_DOLLAR,
        TransactionCode.LOAN_ACCOUNT_DEBIT,
        TransactionCode.LOAN_ACCOUNT_DEBIT_RETURN,
    }
)

CREDIT_TRANSACTION_CODES = frozenset(
    {
        TransactionCode.DEMAND_CREDIT_RESERVED,
        TransactionCode.DEMAND_CREDIT_RETURN,
        TransactionCode.DEMAND_CREDIT,
        TransactionCode.DEMAND_CREDIT_PRENOTIFICATION,
        TransactionCode.DEMAND_CREDIT_ZERO_DOLLAR,
        TransactionCode.SAVINGS_ACCOUNT_CREDIT_RESERVED,
        TransactionCode.SAVINGS_ACCOUNT_CREDIT_RETURN,
        TransactionCode.SAVINGS_ACCOUNT_CREDIT,
        TransactionCode.SAVINGS_ACCOUNT_CREDIT_PRENOTIFICATION,
        TransactionCode.SAVINGS_ACCOUNT_CREDIT_ZERO_DOLLAR,
        TransactionCode.GENERAL_LEDGER_CREDIT_RETURN,
        TransactionCode.GENERAL_LEDGER_CREDIT,
        TransactionCode.GENERAL_LEDGER_CREDIT_PRENOTIFICATION,
        TransactionCode.GENERAL_LEDGER_CREDIT_ZERO_DOLLAR,
        TransactionCode.LOAN_ACCOUNT_CREDIT_RETURN,
        TransactionCode.LOAN_ACCOUNT_CREDIT,
        TransactionCode.LOAN_ACCOUNT_CREDIT_PRENOTIFICATION,
        TransactionCode.LOAN_ACCOUNT_CREDIT_ZERO_DOLLAR,
    }
)

ADVICE_TRANSACTION_CODES = frozenset(
    {
        TransactionCode.ORIGINATED_ACH_DEBITS_CREDIT,
        TransactionCode.ORIGINATED_ACH_CREDITS_DEBIT,
        TransactionCode.RECEIVED_ACH_CREDITS_CREDIT,
        TransactionCode.RECEIVED_ACH_DEBITS_DEBIT,
        TransactionCode.REJECTED_ACH_CREDITS_CREDIT,
        TransactionCode.REJECTED_ACH_DEBITS_DEBIT,
        TransactionCode.SUMMARY_CREDIT,
        TransactionCode.SUMMARY_DEBIT,
    }
)

SERVICE_CLASS_MAPPING = {
    ServiceClassCode.MIXED: CREDIT_TRANSACTION_CODES | DEBIT_TRANSACTION_CODES,
    ServiceClassCode.CREDITS_ONLY: CREDIT_TRANSACTION_CODES,
    ServiceClassCode.DEBITS_ONLY: DEBIT_TRANSACTION_CODES,
    ServiceClassCode.ADVICES: ADVICE_TRANSACTION_CODES,
}
