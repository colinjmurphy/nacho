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
