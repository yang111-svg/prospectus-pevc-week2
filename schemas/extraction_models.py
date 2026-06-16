"""
Pydantic 妯″瀷瀹氫箟 -- 鐢ㄤ簬 week2 JSONL 鎶藉彇缁撴灉鐨勬牎楠屻€?

涓ょ璁板綍绫诲瀷:
  - SubscriptionFlow  : 璁ょ即/澧炶祫娴佹按
  - EquitySnapshot     : 鑲℃潈缁撴瀯鏃剁偣蹇収
"""

from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, field_validator


# ---------------------------------------------------------------------------
# 鏋氫妇 / 鍏叡瀛楁
# ---------------------------------------------------------------------------

class RecordType(str, Enum):
    SUBSCRIPTION_FLOW = "subscription_flow"
    EQUITY_SNAPSHOT = "equity_snapshot"


# ---------------------------------------------------------------------------
# SubscriptionFlow 璁ょ即娴佹按
# ---------------------------------------------------------------------------

class SubscriptionFlow(BaseModel):
    """鍗曟潯璁ょ即/澧炶祫璁板綍"""

    record_type: str = Field(..., description='蹇呴』涓?"subscription_flow"')
    company_name: str = Field(..., description="鍏徃鍏ㄧО")
    stock_code: str = Field(..., description="鑲＄エ浠ｇ爜")
    subscription_date: Optional[str] = Field(None, description="璁ょ即鏃ユ湡 (YYYY-MM-DD 鎴?YYYY-MM 鎴?YYYY)")
    investor_name: str = Field(..., description="鎶曡祫鑰呭悕绉?)
    investor_type: Optional[str] = Field(None, description="鎶曡祫鑰呯被鍨?(PE/VC/澶╀娇/浜т笟璧勬湰/鏀垮簻寮曞鍩洪噾/涓汉/鍏朵粬)")
    event_type: Optional[str] = Field(None, description="浜嬩欢绫诲瀷 (澧炶祫/鑲℃潈杞/鍑鸿祫璁よ喘/鍏朵粬)")
    subscription_qty_wan: Optional[float] = Field(None, description="璁ょ即鑲℃暟 (涓囪偂)")
    subscription_amount_wan: Optional[float] = Field(None, description="璁ょ即閲戦 (涓囧厓)")
    subscription_price: Optional[float] = Field(None, description="姣忚偂璁よ喘浠锋牸 (鍏?鑲?")
    currency: Optional[str] = Field(None, description="璐у竵 (CNY/USD/鍏朵粬)")
    evidence_text: Optional[str] = Field(None, description="鎷涜偂涔﹀師鏂囪瘉鎹墖娈?)
    extraction_notes: Optional[str] = Field(None, description="鎻愬彇澶囨敞")

    @field_validator("record_type")
    @classmethod
    def validate_record_type(cls, v: str) -> str:
        if v != RecordType.SUBSCRIPTION_FLOW.value:
            raise ValueError(f'record_type 蹇呴』涓?"{RecordType.SUBSCRIPTION_FLOW.value}", 瀹為檯涓?"{v}"')
        return v

    @field_validator("subscription_qty_wan", "subscription_amount_wan", "subscription_price", mode="before")
    @classmethod
    def validate_non_negative(cls, v, info):
        # 鍏佽鑲℃潈杞鍦烘櫙涓嬬殑璐熸暟锛堝嚭璁╂柟锛?
        event_type = info.data.get("event_type", "")
        if event_type and ("杞" in event_type or "鍑忚祫" in event_type):
            return v
        if v is not None and isinstance(v, (int, float)) and v < 0:
            raise ValueError("鏁板€间笉鑳戒负璐熸暟锛堥潪鑲℃潈杞/鍑忚祫鍦烘櫙锛?)
        return v


# ---------------------------------------------------------------------------
# EquitySnapshot 鑲℃潈蹇収 -- 鑲′笢绾у埆
# ---------------------------------------------------------------------------

class ShareholderDetail(BaseModel):
    """鍗曚釜鑲′笢鍦ㄦ煇涓€鏃剁偣鐨勬寔鑲′俊鎭?""

    shareholder_name: str = Field(..., description="鑲′笢鍚嶇О")
    shares: Optional[float] = Field(None, description="鎸佽偂鏁伴噺 (涓囪偂)")
    shareholding_pct: Optional[float] = Field(None, description="鎸佽偂姣斾緥 (%)")
    shareholder_type: Optional[str] = Field(None, description="鑲′笢绫诲瀷 (鍒涘浜?PE/VC/鍛樺伐鎸佽偂骞冲彴/鍏朵粬)")


# ---------------------------------------------------------------------------
# EquitySnapshot 鑲℃潈蹇収
# ---------------------------------------------------------------------------

class EquitySnapshot(BaseModel):
    """鏌愪竴鏃剁偣鐨勮偂鏉冪粨鏋勫揩鐓?""

    record_type: str = Field(..., description='蹇呴』涓?"equity_snapshot"')
    company_name: str = Field(..., description="鍏徃鍏ㄧО")
    stock_code: str = Field(..., description="鑲＄エ浠ｇ爜")
    snapshot_label: str = Field(..., description="鏃剁偣鏍囩 (濡?t0, t1, t2 ...)")
    snapshot_date: Optional[str] = Field(None, description="蹇収鏃ユ湡 (YYYY-MM-DD 鎴?YYYY-MM 鎴?YYYY)")
    total_shares: Optional[float] = Field(None, description="鍏徃鎬昏偂鏈?(涓囪偂)")
    registered_capital: Optional[float] = Field(None, description="娉ㄥ唽璧勬湰 (涓囧厓)")
    shareholders: list[ShareholderDetail] = Field(default_factory=list, description="鑲′笢鍒楄〃")
    evidence_text: Optional[str] = Field(None, description="鎷涜偂涔﹀師鏂囪瘉鎹墖娈?)
    extraction_notes: Optional[str] = Field(None, description="鎻愬彇澶囨敞")

    @field_validator("record_type")
    @classmethod
    def validate_record_type(cls, v: str) -> str:
        if v != RecordType.EQUITY_SNAPSHOT.value:
            raise ValueError(f'record_type 蹇呴』涓?"{RecordType.EQUITY_SNAPSHOT.value}", 瀹為檯涓?"{v}"')
        return v

