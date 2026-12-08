from pathlib import Path

import pandas as pd
import streamlit as st

from finance_core import (
    FinancialModel,
    financial_summary_data,
    fmt_payback,
    fmt_pct,
)

APP_DIR = Path(__file__).resolve().parent
LOGO_PATH = APP_DIR / "assets" / "logo.png"

st.set_page_config(
    page_title="南水北调｜风电项目财务评价系统",
    page_icon="🌬️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================================
# 页面样式
# ============================================================
st.markdown(
    """
    <style>
    .stApp {
        background:
            radial-gradient(
                circle at 92% 0%,
                rgba(8, 126, 164, 0.09),
                transparent 28%
            ),
            linear-gradient(180deg, #F8FBFD 0%, #F3F6FA 100%);
    }

    .block-container {
        max-width: 1500px;
        padding-top: 1.6rem;
        padding-bottom: 3rem;
        padding-left: 2.5rem;
        padding-right: 2.5rem;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(
            180deg,
            #F8FBFD 0%,
            #EEF4F8 100%
        );
        border-right: 1px solid #DCE6ED;
    }

    [data-testid="stSidebar"] .block-container {
        padding-top: 1.5rem;
        padding-left: 1.2rem;
        padding-right: 1.2rem;
    }

    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        color: #123F5A;
        font-size: 1.05rem;
        font-weight: 700;
        padding-top: 0.7rem;
    }

    [data-testid="stSidebar"] [data-testid="stNumberInput"] label {
        font-size: 0.78rem;
    }

    .brand-eyebrow {
        color: #087EA4;
        font-size: 0.76rem;
        font-weight: 700;
        letter-spacing: 0.18em;
        margin-bottom: 0.35rem;
    }

    .brand-title {
        color: #123F5A;
        font-size: 2.05rem;
        font-weight: 750;
        letter-spacing: 0.02em;
        line-height: 1.25;
        margin: 0;
    }

    .brand-subtitle {
        color: #607D8B;
        font-size: 0.96rem;
        margin-top: 0.5rem;
    }

    .brand-tags {
        margin-top: 0.7rem;
        margin-bottom: 1rem;
    }

    .brand-tag {
        display: inline-block;
        color: #17647E;
        background: #E7F4F8;
        border: 1px solid #CDE7EF;
        border-radius: 999px;
        padding: 0.22rem 0.7rem;
        margin-right: 0.4rem;
        font-size: 0.75rem;
        font-weight: 600;
    }

    .logo-fallback {
        width: 78px;
        height: 78px;
        border-radius: 18px;
        background: linear-gradient(135deg, #075E83, #14A4B8);
        color: white;
        display: flex;
        align-items: center;
        justify-content: center;
        text-align: center;
        font-size: 0.86rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        box-shadow: 0 8px 22px rgba(7, 94, 131, 0.18);
    }

    .hero-divider {
        height: 1px;
        background: linear-gradient(
            90deg,
            #087EA4 0%,
            #D7E5EC 42%,
            transparent 100%
        );
        margin: 0.5rem 0 1.3rem 0;
    }

    .sidebar-brand {
        color: #123F5A;
        font-size: 1.12rem;
        font-weight: 750;
        margin-bottom: 0.2rem;
    }

    .sidebar-caption {
        color: #78909C;
        font-size: 0.75rem;
        margin-bottom: 1rem;
    }

    div.stButton > button[kind="primary"] {
        min-height: 3rem;
        border: none;
        border-radius: 10px;
        background: linear-gradient(90deg, #076B91, #0B9AAD);
        box-shadow: 0 6px 16px rgba(8, 126, 164, 0.20);
        font-size: 1rem;
        font-weight: 700;
        letter-spacing: 0.08em;
    }

    div.stButton > button[kind="primary"]:hover {
        background: linear-gradient(90deg, #075E83, #087EA4);
        box-shadow: 0 8px 20px rgba(8, 126, 164, 0.28);
        transform: translateY(-1px);
    }

    [data-testid="stMetric"] {
        background: rgba(255, 255, 255, 0.96);
        border: 1px solid #DFE9EF;
        border-top: 3px solid #0B8CA6;
        border-radius: 12px;
        padding: 1.05rem 1.15rem;
        box-shadow: 0 5px 18px rgba(22, 50, 79, 0.06);
    }

    [data-testid="stMetricLabel"] {
        color: #607D8B;
        font-weight: 600;
    }

    [data-testid="stMetricValue"] {
        color: #123F5A;
        font-weight: 750;
    }

    [data-testid="stDataFrame"] {
        background: white;
        border: 1px solid #DFE9EF;
        border-radius: 12px;
        padding: 0.35rem;
        box-shadow: 0 5px 18px rgba(22, 50, 79, 0.04);
    }

    [data-testid="stAlert"] {
        border-radius: 10px;
    }

    h2,
    h3 {
        color: #123F5A;
    }

    hr {
        margin-top: 1.5rem;
        margin-bottom: 1.5rem;
    }

    .app-footer {
        color: #78909C;
        text-align: center;
        font-size: 0.78rem;
        margin-top: 2.5rem;
        padding-top: 1.2rem;
        border-top: 1px solid #DFE9EF;
    }

    @media (max-width: 900px) {
        .block-container {
            padding-left: 1rem;
            padding-right: 1rem;
        }

        .brand-title {
            font-size: 1.55rem;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ============================================================
# 五组逐年运营参数配置
# ============================================================
ANNUAL_CONFIGS = [
    {
        "label": "利用小时数",
        "prefix": "hours",
        "default": 2238.0,
        "step": 1.0,
        "format": "%.1f",
        "min": 0.0,
        "max": None,
        "unit": "h",
    },
    {
        "label": "限电率",
        "prefix": "curtail",
        "default": 3.0,
        "step": 0.1,
        "format": "%.2f",
        "min": 0.0,
        "max": 100.0,
        "unit": "%",
    },
    {
        "label": "含税上网电价",
        "prefix": "tariff",
        "default": 0.2463,
        "step": 0.0001,
        "format": "%.4f",
        "min": 0.0,
        "max": None,
        "unit": "元/kWh",
    },
    {
        "label": "经营成本",
        "prefix": "operation_cost",
        "default": 0.09,
        "step": 0.01,
        "format": "%.4f",
        "min": 0.0,
        "max": None,
        "unit": "元/W",
    },
    {
        "label": "资本成本率（EVA）",
        "prefix": "capital_cost",
        "default": 8.0,
        "step": 0.1,
        "format": "%.2f",
        "min": 0.0,
        "max": None,
        "unit": "%",
    },
]

# ============================================================
# 逐年参数处理函数
# ============================================================
def annual_key(prefix, year):
    """生成某个运营年输入框的session_state键名。"""
    return f"{prefix}_year_{year}"

def ensure_year_value(prefix, year, default_value):
    """首次显示年度输入框前，为其设置默认值。"""
    key = annual_key(prefix, year)

    if key not in st.session_state:
        st.session_state[key] = float(default_value)

def fill_following_years(prefix, source_year, years):
    """
    使用某一年的数值，填充该年之后的所有运营年。

    例如：
    点击第10年的“→”，则第11年至运营期末均采用第10年的数值，
    第1年至第9年保持不变。
    """
    source_key = annual_key(prefix, source_year)
    source_value = st.session_state.get(source_key)

    if source_value is None:
        return

    for year in range(source_year + 1, years + 1):
        st.session_state[annual_key(prefix, year)] = float(
            source_value
        )

def reset_annual_values(prefix, years, default_value):
    """将本组参数的全部年份恢复为默认值。"""
    for year in range(1, years + 1):
        st.session_state[annual_key(prefix, year)] = float(
            default_value
        )

def annual_sidebar_inputs(config, years):
    """
    在左侧生成逐年输入框。

    每行2个年份；
    每个年份输入框右侧的“→”按钮，用于填充后续年份。
    """
    prefix = config["prefix"]
    default_value = config["default"]
    values = {}

    widget_kwargs = {
        "min_value": float(config["min"]),
        "step": float(config["step"]),
        "format": config["format"],
    }

    if config["max"] is not None:
        widget_kwargs["max_value"] = float(config["max"])

    with st.expander(
        f"{config['label']}（{config['unit']}）",
        expanded=False,
    ):
        st.caption(
            "每年均可单独填写。修改某年后，点击该年右侧的“→”，"
            "即可用该年数值填充后续所有年份。"
        )

        # 左侧栏较窄，因此每行排列2个年份。
        years_per_row = 2

        for row_start in range(1, years + 1, years_per_row):
            row_end = min(
                row_start + years_per_row - 1,
                years,
            )
            row_years = list(range(row_start, row_end + 1))

            columns = st.columns(
                [3.4, 0.9, 3.4, 0.9],
                gap="small",
                vertical_alignment="bottom",
            )

            for index, year in enumerate(row_years):
                ensure_year_value(
                    prefix,
                    year,
                    default_value,
                )

                input_column = columns[index * 2]
                button_column = columns[index * 2 + 1]

                with input_column:
                    values[year] = float(
                        st.number_input(
                            label=f"第{year}年",
                            key=annual_key(prefix, year),
                            **widget_kwargs,
                        )
                    )

                with button_column:
                    st.button(
                        "→",
                        key=f"{prefix}_fill_after_{year}",
                        on_click=fill_following_years,
                        args=(prefix, year, years),
                        use_container_width=True,
                        help=(
                            f"用第{year}年的数值填充第{year + 1}年"
                            f"至第{years}年；之前的年份不变。"
                            if year < years
                            else "这是最后一个运营年，无后续年份。"
                        ),
                        disabled=(year == years),
                    )

        st.button(
            "本组全部恢复默认值",
            key=f"{prefix}_reset_all",
            on_click=reset_annual_values,
            args=(prefix, years, default_value),
            use_container_width=True,
        )

    return values

# ============================================================
# 品牌页头
# ============================================================
logo_column, title_column = st.columns(
    [0.8, 9.2],
    vertical_alignment="center",
)

with logo_column:
    if LOGO_PATH.is_file():
        st.image(str(LOGO_PATH), width=88)
    else:
        st.markdown(
            '<div class="logo-fallback">南水北调</div>',
            unsafe_allow_html=True,
        )

with title_column:
    st.markdown(
        """
        <div class="brand-eyebrow">
            FINANCIAL EVALUATION PLATFORM
        </div>
        <div class="brand-title">
            风电项目财务评价系统
        </div>
        <div class="brand-subtitle">
            投资测算 · 融资分析 · 盈利能力评价 · 经济增加值分析
        </div>
        <div class="brand-tags">
            <span class="brand-tag">专业测算</span>
            <span class="brand-tag">全程可追溯</span>
            <span class="brand-tag">辅助投资决策</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown(
    '<div class="hero-divider"></div>',
    unsafe_allow_html=True,
)

st.info(
    "金额单位除特别说明外均为万元。"
    "所有基础参数及各运营年数据均在左侧填写。"
    "修改某一年后，点击该年右侧的“→”，可填充后续所有年份。"
)

st.sidebar.markdown(
    '<div class="sidebar-brand">项目测算参数</div>'
    '<div class="sidebar-caption">'
    '所有输入均在左侧完成，填写后点击底部“开始计算”'
    "</div>",
    unsafe_allow_html=True,
)

# ============================================================
# 左侧：全部参数输入
# ============================================================
with st.sidebar:
    st.header("1. 项目基本信息")

    capacity = st.number_input(
        "装机容量（MW）",
        min_value=0.01,
        max_value=10000.0,
        value=100.0,
        step=1.0,
    )

    build_years = int(
        st.number_input(
            "建设期（年）",
            min_value=1,
            max_value=10,
            value=1,
            step=1,
        )
    )

    operation_years = int(
        st.number_input(
            "运营期（年）",
            min_value=1,
            max_value=50,
            value=20,
            step=1,
        )
    )

    working_capital = st.number_input(
        "流动资金（万元）",
        min_value=0.0,
        value=300.0,
        step=10.0,
    )

    wc_ratio_pct = st.number_input(
        "流动资金资本金比例（%）",
        min_value=0.0,
        max_value=100.0,
        value=100.0,
    )

    benchmark_rate_pct = st.number_input(
        "行业基准收益率，所得税后（%）",
        min_value=0.0,
        value=5.0,
        step=0.1,
    )

    equity_benchmark_pct = st.number_input(
        "资本金基准收益率（%）",
        min_value=0.0,
        value=8.0,
        step=0.1,
    )

    st.header("2. 投资与融资")

    unit_static_investment = st.number_input(
        "单位静态投资（元/W）",
        min_value=0.0,
        value=4.85,
        step=0.01,
        format="%.4f",
    )

    static_investment = (
        unit_static_investment * capacity * 100.0
    )

    st.metric(
        "建设投资合计（万元）",
        f"{static_investment:,.2f}",
    )

    vat_credit_rate_pct = st.number_input(
        "固定资产进项比例（%）",
        min_value=0.0,
        max_value=100.0,
        value=10.0,
    )

    equity_ratio_pct = st.number_input(
        "资本金比例（%）",
        min_value=0.0,
        max_value=100.0,
        value=20.0,
    )

    loan_rate_pct = st.number_input(
        "贷款利率（%）",
        min_value=0.0,
        value=3.5,
        step=0.1,
    )

    loan_term = int(
        st.number_input(
            "贷款期限（年）",
            min_value=1,
            max_value=operation_years,
            value=min(15, operation_years),
            step=1,
        )
    )

    repayment_method = st.radio(
        "还款方式",
        options=["EMI", "PRINCIPAL"],
        format_func=lambda value: (
            "等额本息（EMI）"
            if value == "EMI"
            else "等额本金（PRINCIPAL）"
        ),
    )

    st.header("3. 折旧与税收")

    depreciation_years = int(
        st.number_input(
            "折旧期（年）",
            min_value=1,
            max_value=operation_years,
            value=min(20, operation_years),
            step=1,
        )
    )

    salvage_rate_pct = st.number_input(
        "残值率（%）",
        min_value=0.0,
        max_value=100.0,
        value=5.0,
    )

    income_tax_rate_pct = st.number_input(
        "企业所得税率（%）",
        min_value=0.0,
        value=25.0,
    )

    vat_rate_pct = st.number_input(
        "增值税率（%）",
        min_value=0.0,
        value=13.0,
    )

    loss_carry_years = int(
        st.selectbox(
            "亏损结转年限（年）",
            options=[5, 10],
            index=0,
        )
    )

    tax_3half = st.checkbox(
        "三免三减半",
        value=True,
    )

    tax_west = st.checkbox(
        "西部大开发优惠",
        value=False,
    )

    west_tax_rate_pct = 15.0
    west_start = 1
    west_end = min(10, operation_years)

    if tax_west:
        west_tax_rate_pct = st.number_input(
            "西部优惠税率（%）",
            min_value=0.0,
            value=15.0,
        )

        west_start = int(
            st.number_input(
                "西部优惠起始运营年",
                min_value=1,
                max_value=operation_years,
                value=1,
                step=1,
            )
        )

        west_end = int(
            st.number_input(
                "西部优惠结束运营年",
                min_value=1,
                max_value=operation_years,
                value=min(10, operation_years),
                step=1,
            )
        )

        if west_end < west_start:
            st.warning(
                "优惠结束运营年不能早于起始运营年。"
            )

    # ========================================================
    # 4. 左侧逐年运营参数
    # ========================================================
    st.header("4. 各运营年参数")

    st.caption(
        "展开各组即可看到每一年的输入框。"
        "默认各年数值相同，可直接修改任意年份。"
    )

    annual_results = {}

    for annual_config in ANNUAL_CONFIGS:
        annual_results[annual_config["prefix"]] = (
            annual_sidebar_inputs(
                annual_config,
                operation_years,
            )
        )

    st.divider()

    calculate_clicked = st.button(
        "开始计算",
        type="primary",
        use_container_width=True,
    )

# ============================================================
# 提取各年度参数
# ============================================================
hours_by_year = annual_results["hours"]
curtail_rate_by_year = annual_results["curtail"]
tariff_by_year = annual_results["tariff"]
operation_cost_by_year = annual_results["operation_cost"]
capital_cost_rate_by_year = annual_results["capital_cost"]

# ============================================================
# 组织计算参数
# ============================================================
parameters = {
    "capacity": float(capacity),
    "build_years": build_years,
    "op_years": operation_years,
    "working_cap": float(working_capital),
    "wc_ratio": float(wc_ratio_pct) / 100.0,
    "benchmark_rate": float(benchmark_rate_pct) / 100.0,
    "equity_benchmark_rate": (
        float(equity_benchmark_pct) / 100.0
    ),
    "static_investment": float(static_investment),
    "vat_credit_rate": float(vat_credit_rate_pct) / 100.0,
    "equity_ratio": float(equity_ratio_pct) / 100.0,
    "loan_rate": float(loan_rate_pct) / 100.0,
    "loan_term": loan_term,
    "repayment_method": repayment_method,
    "dep_years": depreciation_years,
    "salvage_rate": float(salvage_rate_pct) / 100.0,
    "income_tax_rate": float(income_tax_rate_pct) / 100.0,
    "vat_rate": float(vat_rate_pct) / 100.0,
    "loss_carry_years": loss_carry_years,
    "tax_3half": bool(tax_3half),
    "tax_west": bool(tax_west),
    "west_tax_rate": float(west_tax_rate_pct) / 100.0,
    "west_start": west_start,
    "west_end": west_end,
    "hours": hours_by_year,
    "curtail_rate": curtail_rate_by_year,
    "tariff": tariff_by_year,
    "op_cost": operation_cost_by_year,
    "capital_cost_rate": {
        year: rate / 100.0
        for year, rate in capital_cost_rate_by_year.items()
    },
}

# ============================================================
# 开始计算
# ============================================================
if calculate_clicked:
    # 清除旧结果，避免计算失败后仍展示上一次的数据。
    st.session_state.pop("calculation", None)

    if tax_west and west_end < west_start:
        st.error(
            "计算失败：西部优惠结束运营年不能早于起始运营年。"
        )
    else:
        try:
            with st.spinner("正在计算，请稍候……"):
                result = FinancialModel(parameters).calculate()
                summary_rows = financial_summary_data(result)

            st.session_state.calculation = {
                "result": result,
                "summary_rows": summary_rows,
                "parameters": parameters,
            }

            st.success("计算完成")

        except Exception as exc:
            st.error(f"计算失败：{exc}")

# ============================================================
# 主页面：只展示最近一次计算结果
# ============================================================
if "calculation" in st.session_state:
    calculation = st.session_state.calculation
    result = calculation["result"]

    st.divider()
    st.header("计算结果")
    st.caption(
        "修改左侧任意参数或年度数据后，"
        "需要重新点击左侧“开始计算”。"
    )

    metric_columns = st.columns(4)

    metric_columns[0].metric(
        "税后全投资IRR",
        fmt_pct(result["irr_total"]),
    )

    metric_columns[1].metric(
        "资本金IRR",
        fmt_pct(result["equity_irr_total"]),
    )

    metric_columns[2].metric(
        "税后投资回收期",
        fmt_payback(result["payback"]),
    )

    metric_columns[3].metric(
        "税后项目NPV（万元）",
        f"{result['project_npv_after_tax']:,.2f}",
    )

    st.subheader("财务指标汇总表")

    summary_dataframe = pd.DataFrame(
        calculation["summary_rows"],
        columns=["序号", "输出指标", "数值", "单位"],
    )

    st.dataframe(
        summary_dataframe,
        hide_index=True,
        use_container_width=True,
    )

else:
    st.warning(
        "请在左侧确认参数，然后点击左侧“开始计算”。"
    )import math
import re

# ============================================================streamlit>=1.32,<2
pandas>=2.0,<3
numpy>=1.24,<3
numpy-financial>=1.0,<2
scipy>=1.10,<2

# 通用工具
# ============================================================
def safe_float(value, default=0.0):
    try:
        if isinstance(value, str):
            value = value.replace(",", "").strip()
            if not value:
                return default
        return float(value)
    except (ValueError, TypeError):
        return default

def safe_int(value, default=0):
    try:
        return int(float(safe_float(value, default)))
    except (ValueError, TypeError):
        return default

def zeros(n):
    return [0.0] * n

def fmt_pct(value):
    if value is None or not math.isfinite(value):
        return "无法计算"
    return f"{value * 100:.2f}%"

def fmt_number(value, digits=2):
    if value is None or not math.isfinite(value):
        return "无法计算"
    return f"{value:,.{digits}f}"

def fmt_payback(value):
    if value is None or not math.isfinite(value):
        return "计算期内未回收"
    return f"{value:.2f}年"

def safe_filename(name):
    return re.sub(r'[\\/:*?"<>|]', "_", str(name))

def npv(rate, cashflows):
    """第一笔现金流按第0期处理。"""
    base = 1.0 + rate
    if base <= 0:
        return float("nan")

    result = 0.0
    discount = 1.0

    for cashflow in cashflows:
        result += cashflow / discount
        discount *= base

    return result

def irr(cashflows, low=-0.999999, high=10.0):
    if len(cashflows) < 2:
        return None

    if not (
        any(x < 0 for x in cashflows)
        and any(x > 0 for x in cashflows)
    ):
        return None

    scale = max(1.0, sum(abs(x) for x in cashflows))
    tolerance = 1e-10 * scale

    try:
        f_low = npv(low, cashflows)
        f_high = npv(high, cashflows)
    except (OverflowError, ZeroDivisionError):
        return None

    if not math.isfinite(f_low) or not math.isfinite(f_high):
        return None

    if abs(f_low) <= tolerance:
        return low

    if abs(f_high) <= tolerance:
        return high

    if (f_low > 0) == (f_high > 0):
        return None

    for _ in range(300):
        middle = (low + high) / 2.0

        try:
            f_middle = npv(middle, cashflows)
        except (OverflowError, ZeroDivisionError):
            return None

        if not math.isfinite(f_middle):
            return None

        if abs(f_middle) <= tolerance or high - low < 1e-12:
            return middle

        if (f_low > 0) != (f_middle > 0):
            high = middle
            f_high = f_middle
        else:
            low = middle
            f_low = f_middle

    return (low + high) / 2.0

def payback(cashflows):
    cumulative = 0.0

    for index, cashflow in enumerate(cashflows):
        previous = cumulative
        cumulative += cashflow

        if index == 0:
            if cumulative >= 0:
                return 0.0
            continue

        if previous < 0 <= cumulative and cashflow > 0:
            return index + (-previous) / cashflow

    return None

# ============================================================
# 基础财务模型
# ============================================================
class FinancialModel:
    def __init__(self, parameters):
        self.p = parameters

    @staticmethod
    def year_value(series, year, default):
        if not isinstance(series, dict):
            return safe_float(series, default)

        if year in series:
            return safe_float(series[year], default)

        valid_years = [
            key for key in series
            if isinstance(key, int)
        ]

        if not valid_years:
            return default

        return safe_float(series[max(valid_years)], default)

    def tax_rate(self, operation_year):
        if operation_year <= 0:
            return 0.0

        base_rate = self.p["income_tax_rate"]

        if self.p.get("tax_3half", False):
            if operation_year <= 3:
                return 0.0
            if operation_year <= 6:
                return base_rate * 0.5

        if self.p.get("tax_west", False):
            start = self.p.get("west_start", 1)
            end = self.p.get("west_end", 10)

            if start <= operation_year <= end:
                return self.p.get("west_tax_rate", base_rate)

        return base_rate

    def calculate(self):
        p = self.p

        build_years = int(p.get("build_years", 1))
        operation_years = int(p.get("op_years", 20))
        depreciation_years = int(p["dep_years"])
        loan_term = int(p["loan_term"])
        carry_years = int(p.get("loss_carry_years", 5))

        if build_years < 1:
            raise ValueError("建设期至少为1年")
        if operation_years < 1:
            raise ValueError("运营期必须大于0年")
        if not 1 <= depreciation_years <= operation_years:
            raise ValueError("当前模型要求：1≤折旧期≤运营期")
        if not 1 <= loan_term <= operation_years:
            raise ValueError("贷款期限应在1年至运营期之间")
        if carry_years not in (5, 10):
            raise ValueError("亏损结转年限请填5年或10年")

        years = build_years + operation_years

        capacity = p["capacity"]
        static_investment = p["static_investment"]
        working_capital = p["working_cap"]
        salvage_rate = p["salvage_rate"]
        equity_share = p["equity_ratio"]
        wc_equity_share = p["wc_ratio"]
        loan_rate = p["loan_rate"]
        vat_credit_rate = p.get("vat_credit_rate", 0.1)
        benchmark_rate = p.get("benchmark_rate", 0.05)
        equity_benchmark_rate = p.get("equity_benchmark_rate", 0.08)

        if capacity <= 0 or static_investment <= 0:
            raise ValueError("装机容量和静态投资必须大于0")
        if working_capital < 0:
            raise ValueError("流动资金不能小于0")
        if not 0 <= equity_share <= 1:
            raise ValueError("资本金比例应在0%至100%之间")
        if not 0 <= wc_equity_share <= 1:
            raise ValueError("流动资金资本金比例应在0%至100%之间")
        if not 0 <= salvage_rate <= 1:
            raise ValueError("残值率应在0%至100%之间")
        if not 0 <= vat_credit_rate <= 1:
            raise ValueError("固定资产进项比例应在0%至100%之间")
        if loan_rate < 0:
            raise ValueError("贷款利率不能小于0")

        for name, value in [
            ("行业基准收益率（所得税后）", benchmark_rate),
            ("资本金基准收益率", equity_benchmark_rate),
        ]:
            if not math.isfinite(value) or value < 0:
                raise ValueError(f"{name}不能小于0")

        if p.get("tax_west", False):
            if not (
                1 <= p["west_start"]
                <= p["west_end"]
                <= operation_years
            ):
                raise ValueError(
                    "西部大开发优惠起止年度应在运营期范围内"
                )

        annual_hours = {}

        for operation_year in range(1, operation_years + 1):
            raw_hours = self.year_value(
                p.get("hours", {}),
                operation_year,
                0.0
            )
            curtail_pct = self.year_value(
                p.get("curtail_rate", {}),
                operation_year,
                0.0
            )

            if raw_hours < 0:
                raise ValueError(
                    f"第{operation_year}运营年利用小时数不能小于0"
                )

            if not 0 <= curtail_pct <= 100:
                raise ValueError(
                    f"第{operation_year}运营年限电率应在0%至100%之间"
                )

            annual_hours[operation_year] = (
                raw_hours * (1.0 - curtail_pct / 100.0)
            )

        loan_share = 1.0 - equity_share
        vat_rate = p["vat_rate"]
        surcharge_rate = 0.10
        repayment_method = p.get("repayment_method", "EMI")
        annual_construction = static_investment / build_years

        # 建设期利息
        construction_interest = zeros(years)
        construction_loan_balance = 0.0

        for index in range(build_years):
            current_draw = annual_construction * loan_share

            construction_interest[index] = (
                construction_loan_balance * loan_rate
                + current_draw * loan_rate * 0.5
            )

            construction_loan_balance += current_draw

        construction_interest_total = sum(construction_interest)

        # 固定资产与折旧
        input_vat_credit = static_investment * vat_credit_rate
        gross_fixed_asset = (
            static_investment + construction_interest_total
        )
        fixed_asset_value = gross_fixed_asset - input_vat_credit

        if fixed_asset_value <= 0:
            raise ValueError("固定资产价值必须大于0")

        annual_depreciation = (
            fixed_asset_value
            * (1.0 - salvage_rate)
            / depreciation_years
        )
        salvage_value = fixed_asset_value * salvage_rate

        # 长期借款
        loan_principal = (
            construction_loan_balance
            + construction_interest_total * loan_share
        )
        principal_per_year = loan_principal / loan_term

        if loan_principal <= 0:
            annual_repayment = 0.0
        elif loan_rate > 0:
            factor = (1.0 + loan_rate) ** loan_term
            annual_repayment = (
                loan_principal
                * loan_rate
                * factor
                / (factor - 1.0)
            )
        else:
            annual_repayment = loan_principal / loan_term

        wc_loan_total = (
            working_capital * (1.0 - wc_equity_share)
        )

        revenue = zeros(years)
        generation_mwh = zeros(years)
        operation_cost = zeros(years)
        output_vat = zeros(years)
        vat_payable = zeros(years)
        vat_credit = zeros(years)
        vat_surcharge = zeros(years)
        depreciation = zeros(years)

        long_interest = zeros(years)
        wc_interest = zeros(years)
        st_interest = zeros(years)
        interest = zeros(years)
        principal_paid = zeros(years)

        ebit = zeros(years)
        actual_tax = zeros(years)
        adjusted_tax = zeros(years)
        applied_tax_rate = zeros(years)
        applied_capital_cost_rate = zeros(years)

        project_inflow = zeros(years)
        project_outflow = zeros(years)
        project_cf = zeros(years)

        vat_credit_remaining = input_vat_credit
        loan_balance = loan_principal

        for index in range(years):
            operation_year = index - build_years + 1

            if operation_year <= 0:
                project_outflow[index] = annual_construction
                project_cf[index] = -annual_construction
                continue

            current_generation_mwh = (
                capacity * annual_hours[operation_year]
            )
            generation_mwh[index] = current_generation_mwh

            # MWh换算为万kWh
            generation_10k_kwh = current_generation_mwh / 10.0

            tariff = self.year_value(
                p.get("tariff", {}),
                operation_year,
                0.2463
            )

            if tariff < 0:
                raise ValueError("上网电价不能小于0")

            current_revenue = (
                generation_10k_kwh
                * tariff
                / (1.0 + vat_rate)
            )
            revenue[index] = current_revenue

            unit_cost = self.year_value(
                p.get("op_cost", {}),
                operation_year,
                0.09
            )

            if unit_cost < 0:
                raise ValueError("经营成本不能小于0")

            operation_cost[index] = unit_cost * capacity * 100

            current_output_vat = current_revenue * vat_rate
            output_vat[index] = current_output_vat

            credit_used = min(
                current_output_vat,
                vat_credit_remaining
            )
            vat_credit_remaining -= credit_used
            vat_credit[index] = credit_used

            current_vat_payable = max(
                0.0,
                current_output_vat - credit_used
            )
            vat_payable[index] = current_vat_payable
            vat_surcharge[index] = (
                current_vat_payable * surcharge_rate
            )

            if operation_year <= depreciation_years:
                depreciation[index] = annual_depreciation

            opening_loan = loan_balance
            long_interest_paid = (
                opening_loan * loan_rate
                if opening_loan > 1e-8
                else 0.0
            )
            current_principal = 0.0

            if (
                opening_loan > 1e-8
                and operation_year <= loan_term
            ):
                if repayment_method == "PRINCIPAL":
                    current_principal = min(
                        principal_per_year,
                        opening_loan
                    )
                elif operation_year == loan_term:
                    current_principal = opening_loan
                else:
                    current_principal = min(
                        max(
                            0.0,
                            annual_repayment - long_interest_paid
                        ),
                        opening_loan
                    )

            loan_balance = max(
                0.0,
                opening_loan - current_principal
            )

            long_interest[index] = long_interest_paid
            wc_interest[index] = wc_loan_total * loan_rate
            interest[index] = (
                long_interest[index]
                + wc_interest[index]
                + st_interest[index]
            )
            principal_paid[index] = current_principal

            ebit[index] = (
                current_revenue
                - operation_cost[index]
                - vat_surcharge[index]
                - depreciation[index]
            )

            current_tax_rate = self.tax_rate(operation_year)
            applied_tax_rate[index] = current_tax_rate
            adjusted_tax[index] = (
                max(0.0, ebit[index]) * current_tax_rate
            )

            capital_cost_rate = self.year_value(
                p.get("capital_cost_rate", {}),
                operation_year,
                0.08
            )

            if (
                not math.isfinite(capital_cost_rate)
                or capital_cost_rate < 0
            ):
                raise ValueError(
                    f"第{operation_year}运营年资本成本率无效"
                )

            applied_capital_cost_rate[index] = capital_cost_rate

            inflow = current_revenue + credit_used

            if operation_year == operation_years:
                inflow += salvage_value + working_capital

            project_inflow[index] = inflow

            outflow_before_tax = (
                operation_cost[index]
                + vat_surcharge[index]
            )

            if operation_year == 1:
                outflow_before_tax += working_capital

            project_outflow[index] = (
                outflow_before_tax + adjusted_tax[index]
            )
            project_cf[index] = (
                inflow
                - outflow_before_tax
                - adjusted_tax[index]
            )

        # 所得税与亏损弥补
        taxable_income = zeros(years)
        loss_offset = zeros(years)
        new_tax_loss = zeros(years)
        expired_loss = zeros(years)
        loss_balance = zeros(years)
        losses = []

        for index in range(build_years, years):
            operation_year = index - build_years + 1
            profit_before_tax = ebit[index] - interest[index]
            valid_losses = []

            for loss_year, amount in losses:
                if operation_year - loss_year > carry_years:
                    expired_loss[index] += amount
                elif amount > 1e-12:
                    valid_losses.append([loss_year, amount])

            losses = valid_losses

            if profit_before_tax > 1e-12:
                remaining_profit = profit_before_tax

                for loss in losses:
                    if remaining_profit <= 1e-12:
                        break

                    used = min(remaining_profit, loss[1])
                    loss[1] -= used
                    loss_offset[index] += used
                    remaining_profit -= used

                losses = [
                    item for item in losses
                    if item[1] > 1e-12
                ]

                taxable_income[index] = max(
                    0.0,
                    profit_before_tax - loss_offset[index]
                )

            elif profit_before_tax < -1e-12:
                current_loss = -profit_before_tax
                new_tax_loss[index] = current_loss
                losses.append([operation_year, current_loss])

            actual_tax[index] = (
                taxable_income[index]
                * applied_tax_rate[index]
            )
            loss_balance[index] = sum(
                item[1] for item in losses
            )

        # 资本金现金流
        equity_cf = zeros(years)

        for index in range(years):
            operation_year = index - build_years + 1

            if operation_year <= 0:
                equity_cf[index] = -(
                    annual_construction
                    + construction_interest[index]
                ) * equity_share
                continue

            equity_inflow = (
                revenue[index] + vat_credit[index]
            )

            if operation_year == operation_years:
                equity_inflow += (
                    salvage_value
                    + working_capital * wc_equity_share
                )

            equity_outflow = (
                principal_paid[index]
                + interest[index]
                + operation_cost[index]
                + vat_surcharge[index]
                + actual_tax[index]
            )

            if operation_year == 1:
                equity_outflow += (
                    working_capital * wc_equity_share
                )

            equity_cf[index] = (
                equity_inflow - equity_outflow
            )

        pre_tax_cf = [
            project_cf[i] + adjusted_tax[i]
            for i in range(years)
        ]

        return {
            "years": years,
            "build_years": build_years,
            "op_years": operation_years,
            "capacity": capacity,
            "benchmark_rate": benchmark_rate,
            "equity_benchmark_rate": equity_benchmark_rate,
            "generation_mwh": generation_mwh,
            "construction_interest": construction_interest,
            "construction_interest_total": construction_interest_total,
            "gross_fixed_asset": gross_fixed_asset,
            "fixed_asset_value": fixed_asset_value,
            "annual_depreciation": annual_depreciation,
            "input_vat_credit": input_vat_credit,
            "loan_principal": loan_principal,
            "loan_rate": loan_rate,
            "wc_loan": wc_loan_total,
            "revenue": revenue,
            "op_cost": operation_cost,
            "output_vat": output_vat,
            "vat_payable": vat_payable,
            "vat_credit": vat_credit,
            "vat_surcharge": vat_surcharge,
            "vat_rate": vat_rate,
            "dep": depreciation,
            "long_interest": long_interest,
            "wc_interest": wc_interest,
            "st_interest": st_interest,
            "interest": interest,
            "principal_paid": principal_paid,
            "ebit": ebit,
            "tax": actual_tax,
            "adjusted_tax": adjusted_tax,
            "applied_tax_rate": applied_tax_rate,
            "applied_capital_cost_rate": applied_capital_cost_rate,
            "taxable_income": taxable_income,
            "loss_offset": loss_offset,
            "new_tax_loss": new_tax_loss,
            "expired_loss": expired_loss,
            "loss_balance": loss_balance,
            "inflow": project_inflow,
            "outflow": project_outflow,
            "pre_tax_cf": pre_tax_cf,
            "project_cf": project_cf,
            "equity_cf": equity_cf,
            "irr_pre_tax_total": irr(pre_tax_cf),
            "irr_total": irr(project_cf),
            "equity_irr_total": irr(equity_cf),
            "project_npv_after_tax": npv(
                benchmark_rate,
                project_cf
            ),
            "equity_npv": npv(
                equity_benchmark_rate,
                equity_cf
            ),
            "payback": payback(project_cf),
            "equity_payback": payback(equity_cf),
            "static_inv": static_investment,
            "salvage": salvage_value,
            "working_cap": working_capital,
            "wc_ratio": wc_equity_share,
            "equity_ratio": equity_share,
            "vat_credit_rate": vat_credit_rate,
        }

# ============================================================
# 投资使用与资金筹措
# ============================================================
def investment_funding_data(r):
    n = r["years"]
    b = r["build_years"]
    er = r["equity_ratio"]
    wcr = r["wc_ratio"]
    ls = 1.0 - er

    annual = r["static_inv"] / b
    wc = r["working_cap"]

    construction_use = zeros(n)
    interest_use = zeros(n)
    wc_use = zeros(n)
    construction_equity = zeros(n)
    wc_equity = zeros(n)
    construction_loan = zeros(n)
    interest_loan = zeros(n)
    wc_loan = zeros(n)

    for i in range(b):
        ci = r["construction_interest"][i]
        construction_use[i] = annual
        interest_use[i] = ci
        construction_equity[i] = (annual + ci) * er
        construction_loan[i] = annual * ls
        interest_loan[i] = ci * ls

    wc_use[b] = wc
    wc_equity[b] = wc * wcr
    wc_loan[b] = wc * (1.0 - wcr)

    total_use = [
        construction_use[i] + interest_use[i] + wc_use[i]
        for i in range(n)
    ]
    total_equity = [
        construction_equity[i] + wc_equity[i]
        for i in range(n)
    ]
    long_loan = [
        construction_loan[i] + interest_loan[i]
        for i in range(n)
    ]
    total_funding = [
        total_equity[i] + long_loan[i] + wc_loan[i]
        for i in range(n)
    ]

    return {
        "construction_use": construction_use,
        "interest_use": interest_use,
        "working_capital_use": wc_use,
        "total_use": total_use,
        "construction_equity": construction_equity,
        "working_capital_equity": wc_equity,
        "total_equity": total_equity,
        "construction_loan": construction_loan,
        "capitalized_interest_loan": interest_loan,
        "long_term_loan": long_loan,
        "working_capital_loan": wc_loan,
        "total_funding": total_funding,
        "balance": [
            total_funding[i] - total_use[i]
            for i in range(n)
        ],
    }

# ============================================================
# 借款还本付息
# ============================================================
def loan_schedule_data(r):
    n = r["years"]
    b = r["build_years"]
    op_years = r["op_years"]

    loan_share = 1.0 - r["equity_ratio"]
    annual = r["static_inv"] / b

    opening = zeros(n)
    closing = zeros(n)
    new_borrowing = zeros(n)
    construction_draw = zeros(n)
    capitalized_loan = zeros(n)
    wc_principal = zeros(n)
    total_interest = zeros(n)
    total_service = zeros(n)

    icr = [None] * n
    dscr = [None] * n
    balance = 0.0

    for i in range(n):
        opening[i] = balance

        if i < b:
            construction_draw[i] = annual * loan_share
            capitalized_loan[i] = (
                r["construction_interest"][i] * loan_share
            )
            new_borrowing[i] = (
                construction_draw[i] + capitalized_loan[i]
            )
            balance += new_borrowing[i]
        else:
            operation_year = i - b + 1

            balance = max(
                0.0,
                balance - r["principal_paid"][i]
            )

            if operation_year == op_years:
                wc_principal[i] = r["wc_loan"]

            total_interest[i] = r["interest"][i]
            total_service[i] = (
                r["principal_paid"][i]
                + wc_principal[i]
                + total_interest[i]
            )

            if total_interest[i] > 1e-12:
                icr[i] = r["ebit"][i] / total_interest[i]

            if total_service[i] > 1e-12:
                available = (
                    r["ebit"][i]
                    + r["dep"][i]
                    - r["tax"][i]
                )
                dscr[i] = available / total_service[i]

        closing[i] = balance

    return {
        "opening": opening,
        "closing": closing,
        "new_borrowing": new_borrowing,
        "construction_draw": construction_draw,
        "capitalized_interest_loan": capitalized_loan,
        "principal": r["principal_paid"][:],
        "interest_payment": r["long_interest"][:],
        "working_capital_interest": r["wc_interest"][:],
        "working_capital_principal": wc_principal,
        "short_term_interest": r["st_interest"][:],
        "total_interest": total_interest,
        "total_debt_service": total_service,
        "interest_coverage": icr,
        "debt_service_coverage": dscr,
    }

# ============================================================
# 财务计划现金流量表
# ============================================================
def financial_plan_data(r):
    n = r["years"]
    b = r["build_years"]
    wc = r["working_cap"]
    funding = investment_funding_data(r)

    sales = r["revenue"][:]
    output_vat = r["output_vat"][:]
    subsidy = zeros(n)
    other_operating_inflow = zeros(n)

    operating_inflow = [
        sales[i]
        + output_vat[i]
        + subsidy[i]
        + other_operating_inflow[i]
        for i in range(n)
    ]

    operating_cost = r["op_cost"][:]
    input_vat = zeros(n)
    surcharge = r["vat_surcharge"][:]
    vat = r["vat_payable"][:]
    income_tax = r["tax"][:]
    other_operating_outflow = zeros(n)

    operating_outflow = [
        operating_cost[i]
        + input_vat[i]
        + surcharge[i]
        + vat[i]
        + income_tax[i]
        + other_operating_outflow[i]
        for i in range(n)
    ]

    operating_net = [
        operating_inflow[i] - operating_outflow[i]
        for i in range(n)
    ]

    investing_inflow = zeros(n)
    investing_inflow[-1] = r["salvage"] + wc

    construction = funding["construction_use"][:]
    maintenance = zeros(n)
    working_capital = funding["working_capital_use"][:]
    other_investing_outflow = zeros(n)

    investing_outflow = [
        construction[i]
        + maintenance[i]
        + working_capital[i]
        + other_investing_outflow[i]
        for i in range(n)
    ]

    investing_net = [
        investing_inflow[i] - investing_outflow[i]
        for i in range(n)
    ]

    equity_input = funding["total_equity"][:]
    construction_loan = funding["long_term_loan"][:]
    wc_loan = funding["working_capital_loan"][:]
    bonds = zeros(n)
    short_loan = zeros(n)
    other_financing_inflow = zeros(n)

    financing_inflow = [
        equity_input[i]
        + construction_loan[i]
        + wc_loan[i]
        + bonds[i]
        + short_loan[i]
        + other_financing_inflow[i]
        for i in range(n)
    ]

    interest_payment = zeros(n)
    principal_payment = r["principal_paid"][:]
    dividend = zeros(n)
    other_financing_outflow = zeros(n)

    for i in range(n):
        interest_payment[i] = (
            r["construction_interest"][i]
            if i < b
            else r["interest"][i]
        )

    principal_payment[-1] += r["wc_loan"]

    financing_outflow = [
        interest_payment[i]
        + principal_payment[i]
        + dividend[i]
        + other_financing_outflow[i]
        for i in range(n)
    ]

    financing_net = [
        financing_inflow[i] - financing_outflow[i]
        for i in range(n)
    ]

    net_cashflow = [
        operating_net[i]
        + investing_net[i]
        + financing_net[i]
        for i in range(n)
    ]

    cumulative_cash = []
    cumulative = 0.0

    for value in net_cashflow:
        cumulative += value
        cumulative_cash.append(cumulative)

    return {
        "operating_net": operating_net,
        "operating_inflow": operating_inflow,
        "sales": sales,
        "output_vat": output_vat,
        "subsidy": subsidy,
        "operating_other_inflow": other_operating_inflow,
        "operating_outflow": operating_outflow,
        "operating_cost": operating_cost,
        "input_vat": input_vat,
        "surcharge": surcharge,
        "vat": vat,
        "income_tax": income_tax,
        "operating_other_outflow": other_operating_outflow,
        "investing_net": investing_net,
        "investing_inflow": investing_inflow,
        "investing_outflow": investing_outflow,
        "construction": construction,
        "maintenance": maintenance,
        "working_capital": working_capital,
        "investing_other_outflow": other_investing_outflow,
        "financing_net": financing_net,
        "financing_inflow": financing_inflow,
        "equity_input": equity_input,
        "construction_loan": construction_loan,
        "working_capital_loan": wc_loan,
        "bonds": bonds,
        "short_loan": short_loan,
        "financing_other_inflow": other_financing_inflow,
        "financing_outflow": financing_outflow,
        "interest_payment": interest_payment,
        "principal_payment": principal_payment,
        "dividend": dividend,
        "financing_other_outflow": other_financing_outflow,
        "net_cashflow": net_cashflow,
        "cumulative_cash": cumulative_cash,
    }

# ============================================================
# 资产负债表
# ============================================================
def balance_sheet_data(r):
    n = r["years"]
    b = r["build_years"]
    op_years = r["op_years"]

    plan = financial_plan_data(r)
    loans = loan_schedule_data(r)
    funding = investment_funding_data(r)

    current_assets = []

    for i in range(n):
        if i < b:
            current_assets.append(0.0)
        elif i == n - 1:
            current_assets.append(0.0)
        else:
            current_assets.append(r["working_cap"])

    current_assets_total = zeros(n)
    cip = zeros(n)
    fixed_net = zeros(n)
    intangible_net = zeros(n)
    assets = zeros(n)

    short_loan = zeros(n)
    other_current_liability = zeros(n)
    current_liability_total = zeros(n)
    remaining_input_vat = zeros(n)

    long_debt = loans["closing"][:]
    wc_debt = zeros(n)
    liabilities = zeros(n)

    paid_in_capital = zeros(n)
    capital_reserve = zeros(n)
    surplus_reserve = zeros(n)
    retained_earnings = zeros(n)
    equity = zeros(n)

    cumulative_depreciation = 0.0
    cumulative_vat_credit = 0.0
    cumulative_capital = 0.0
    cumulative_reserve = 0.0
    retained = 0.0

    for i in range(n):
        cumulative_capital += funding["total_equity"][i]
        paid_in_capital[i] = cumulative_capital

        if i < b:
            cip[i] = (
                r["static_inv"]
                + r["construction_interest_total"]
            )
            remaining_input_vat[i] = 0.0
        else:
            operation_year = i - b + 1
            is_final_year = operation_year == op_years

            cumulative_depreciation += r["dep"][i]
            cumulative_vat_credit += r["vat_credit"][i]

            credit_balance = max(
                0.0,
                r["input_vat_credit"] - cumulative_vat_credit
            )

            remaining_input_vat[i] = (
                -credit_balance
                if credit_balance > 1e-12
                else 0.0
            )

            if is_final_year:
                fixed_net[i] = 0.0
                wc_debt[i] = 0.0
            else:
                fixed_net[i] = max(
                    0.0,
                    r["fixed_asset_value"]
                    - cumulative_depreciation
                )
                wc_debt[i] = r["wc_loan"]

            net_profit = (
                r["ebit"][i]
                - r["interest"][i]
                - r["tax"][i]
            )

            reserve = max(
                0.0,
                net_profit - max(0.0, -retained)
            ) * 0.10

            cumulative_reserve += reserve
            retained += net_profit - reserve

        surplus_reserve[i] = cumulative_reserve
        retained_earnings[i] = retained

        current_assets_total[i] = (
            current_assets[i]
            + plan["cumulative_cash"][i]
        )

        assets[i] = (
            current_assets_total[i]
            + cip[i]
            + fixed_net[i]
            + intangible_net[i]
        )

        current_liability_total[i] = (
            short_loan[i]
            + other_current_liability[i]
        )

        liabilities[i] = (
            current_liability_total[i]
            + long_debt[i]
            + wc_debt[i]
            + remaining_input_vat[i]
        )

        equity[i] = (
            paid_in_capital[i]
            + capital_reserve[i]
            + surplus_reserve[i]
            + retained_earnings[i]
        )

    liabilities_and_equity = [
        liabilities[i] + equity[i]
        for i in range(n)
    ]

    debt_asset_ratio = [
        (
            liabilities[i] / assets[i]
            if abs(assets[i]) > 1e-12
            else None
        )
        for i in range(n)
    ]

    return {
        "assets": assets,
        "current_assets_total": current_assets_total,
        "current_assets": current_assets,
        "cumulative_cash": plan["cumulative_cash"][:],
        "cip": cip,
        "fixed_net": fixed_net,
        "intangible_net": intangible_net,
        "liabilities_and_equity": liabilities_and_equity,
        "current_liability_total": current_liability_total,
        "short_loan": short_loan,
        "other_current_liability": other_current_liability,
        "long_debt": long_debt,
        "wc_debt": wc_debt,
        "remaining_input_vat": remaining_input_vat,
        "liabilities": liabilities,
        "equity": equity,
        "paid_in_capital": paid_in_capital,
        "capital_reserve": capital_reserve,
        "surplus_reserve": surplus_reserve,
        "retained_earnings": retained_earnings,
        "balance_check": [
            assets[i] - liabilities_and_equity[i]
            for i in range(n)
        ],
        "debt_asset_ratio": debt_asset_ratio,
    }

# ============================================================
# 利润与利润分配
# ============================================================
def profit_data(r):
    n = r["years"]
    bs = balance_sheet_data(r)

    total_cost = [
        r["op_cost"][i]
        + r["dep"][i]
        + r["interest"][i]
        for i in range(n)
    ]

    profit_before_tax = [
        r["revenue"][i]
        - r["vat_surcharge"][i]
        - total_cost[i]
        for i in range(n)
    ]

    net_profit = [
        profit_before_tax[i] - r["tax"][i]
        for i in range(n)
    ]

    reserve = zeros(n)
    annual_retained = zeros(n)

    for i in range(n):
        previous_reserve = (
            bs["surplus_reserve"][i - 1]
            if i > 0
            else 0.0
        )

        reserve[i] = (
            bs["surplus_reserve"][i] - previous_reserve
        )
        annual_retained[i] = net_profit[i] - reserve[i]

    return {
        "revenue": r["revenue"],
        "surcharge": r["vat_surcharge"],
        "total_cost": total_cost,
        "profit_before_tax": profit_before_tax,
        "loss_offset": r["loss_offset"],
        "taxable_income": r["taxable_income"],
        "tax": r["tax"],
        "net_profit": net_profit,
        "reserve": reserve,
        "annual_retained": annual_retained,
        "retained_earnings": bs["retained_earnings"],
    }

# ============================================================
# EVA
# ============================================================
def eva_data(r):
    n = r["years"]
    b = r["build_years"]
    bs = balance_sheet_data(r)

    net_profit = zeros(n)
    nopat = zeros(n)
    avg_equity = zeros(n)
    avg_liabilities = zeros(n)
    avg_interest_free_cl = zeros(n)
    avg_cip = zeros(n)
    adjusted_capital = zeros(n)
    capital_cost = zeros(n)
    capital_cost_rate = zeros(n)
    eva = zeros(n)
    eva_pv = zeros(n)
    cumulative_eva_pv = zeros(n)

    interest_free_cl = zeros(n)
    first_operation_rate = r["applied_capital_cost_rate"][b]
    discount_factor = 1.0
    cumulative_pv = 0.0

    def average(values, index):
        if index == 0:
            return values[index] / 2.0

        return (
            values[index - 1] + values[index]
        ) / 2.0

    for i in range(n):
        avg_equity[i] = average(bs["equity"], i)
        avg_liabilities[i] = average(bs["liabilities"], i)
        avg_interest_free_cl[i] = average(
            interest_free_cl,
            i
        )
        avg_cip[i] = average(bs["cip"], i)

        adjusted_capital[i] = (
            avg_equity[i]
            + avg_liabilities[i]
            + avg_interest_free_cl[i]
        )

        rate = (
            first_operation_rate
            if i < b
            else r["applied_capital_cost_rate"][i]
        )

        capital_cost_rate[i] = rate
        capital_cost[i] = adjusted_capital[i] * rate

        if i >= b:
            tax_rate = r["applied_tax_rate"][i]
            interest_value = r["interest"][i]

            net_profit[i] = (
                r["ebit"][i]
                - interest_value
                - r["tax"][i]
            )

            nopat[i] = (
                net_profit[i]
                + interest_value * (1.0 - tax_rate)
            )

        if i == 0:
            continue

        eva[i] = nopat[i] - capital_cost[i]
        discount_factor *= 1.0 + rate
        eva_pv[i] = eva[i] / discount_factor
        cumulative_pv += eva_pv[i]
        cumulative_eva_pv[i] = cumulative_pv

    return {
        "nopat": nopat,
        "net_profit": net_profit,
        "interest": r["interest"][:],
        "tax_rate": r["applied_tax_rate"][:],
        "capital_cost": capital_cost,
        "adjusted_capital": adjusted_capital,
        "equity": bs["equity"][:],
        "average_equity": avg_equity,
        "liabilities": bs["liabilities"][:],
        "average_liabilities": avg_liabilities,
        "interest_free_current_liabilities": interest_free_cl,
        "average_interest_free_current_liabilities": (
            avg_interest_free_cl
        ),
        "cip": bs["cip"][:],
        "average_cip": avg_cip,
        "capital_cost_rate": capital_cost_rate,
        "eva": eva,
        "eva_pv": eva_pv,
        "cumulative_eva_pv": cumulative_eva_pv,
        "total_eva_pv": sum(eva_pv),
    }

# ============================================================
# LCOE与财务指标汇总
# ============================================================
def calculate_lcoe(r):
    b = r["build_years"]
    operation_years = r["op_years"]
    rate = r["benchmark_rate"]

    initial_investment_yuan = r["static_inv"] * 10000.0
    discounted_vat_credit_yuan = 0.0
    discounted_operation_cost_yuan = 0.0
    discounted_generation_kwh = 0.0

    for operation_year in range(1, operation_years + 1):
        index = b + operation_year - 1
        discount_factor = (1.0 + rate) ** operation_year

        discounted_vat_credit_yuan += (
            r["vat_credit"][index]
            * 10000.0
            / discount_factor
        )

        discounted_operation_cost_yuan += (
            r["op_cost"][index]
            * 10000.0
            / discount_factor
        )

        discounted_generation_kwh += (
            r["generation_mwh"][index]
            * 1000.0
            / discount_factor
        )

    discounted_salvage_yuan = (
        r["salvage"]
        * 10000.0
        / ((1.0 + rate) ** operation_years)
    )

    numerator = (
        initial_investment_yuan
        - discounted_vat_credit_yuan
        - discounted_salvage_yuan
        + discounted_operation_cost_yuan
    )

    if discounted_generation_kwh <= 1e-12:
        return None

    return numerator / discounted_generation_kwh

def financial_summary_values(r):
    profit = profit_data(r)
    bs = balance_sheet_data(r)
    eva = eva_data(r)
    op_years = r["op_years"]

    total_investment = (
        r["static_inv"]
        + r["construction_interest_total"]
        + r["working_cap"]
    )

    total_equity = (
        (
            r["static_inv"]
            + r["construction_interest_total"]
        )
        * r["equity_ratio"]
        + r["working_cap"] * r["wc_ratio"]
    )

    average_generation = (
        sum(r["generation_mwh"]) / op_years
    )
    average_ebit = sum(r["ebit"]) / op_years
    average_net_profit = (
        sum(profit["net_profit"]) / op_years
    )

    roi = (
        average_ebit / total_investment
        if total_investment > 1e-12
        else None
    )

    average_profit_and_tax = (
        sum(profit["profit_before_tax"])
        + sum(r["vat_surcharge"])
    ) / op_years

    investment_profit_tax_rate = (
        average_profit_and_tax / total_investment
        if total_investment > 1e-12
        else None
    )

    roe = (
        average_net_profit / total_equity
        if total_equity > 1e-12
        else None
    )

    valid_debt_ratios = [
        value for value in bs["debt_asset_ratio"]
        if value is not None and math.isfinite(value)
    ]

    max_debt_asset_ratio = (
        max(valid_debt_ratios)
        if valid_debt_ratios
        else None
    )

    average_fixed_cost = (
        sum(r["dep"]) + sum(r["interest"])
    ) / op_years

    average_contribution = (
        sum(r["revenue"])
        - sum(r["op_cost"])
        - sum(r["vat_surcharge"])
    ) / op_years

    break_even = (
        average_fixed_cost / average_contribution
        if average_contribution > 1e-12
        else None
    )

    return {
        "capacity": r["capacity"],
        "average_generation": average_generation,
        "total_investment": total_investment,
        "static_investment": r["static_inv"],
        "construction_interest": r["construction_interest_total"],
        "working_capital": r["working_cap"],
        "total_revenue": sum(r["revenue"]),
        "total_cost": sum(profit["total_cost"]),
        "total_surcharge": sum(r["vat_surcharge"]),
        "total_profit": sum(profit["profit_before_tax"]),
        "project_payback": r["payback"],
        "project_irr_pre_tax": r["irr_pre_tax_total"],
        "project_irr_after_tax": r["irr_total"],
        "project_npv": r["project_npv_after_tax"],
        "equity_irr": r["equity_irr_total"],
        "equity_npv": r["equity_npv"],
        "roi": roi,
        "investment_profit_tax_rate": investment_profit_tax_rate,
        "roe": roe,
        "max_debt_asset_ratio": max_debt_asset_ratio,
        "break_even": break_even,
        "eva": eva["total_eva_pv"],
        "lcoe": calculate_lcoe(r),
    }

def financial_summary_data(r):
    v = financial_summary_values(r)

    def pct(value):
        if value is None or not math.isfinite(value):
            return "无法计算"
        return f"{value * 100:.2f}"

    payback_text = (
        f"{v['project_payback']:.2f}"
        if v["project_payback"] is not None
        else "计算期内未回收"
    )

    return [
        ("1", "风电装机容量",
         fmt_number(v["capacity"]), "MW"),
        ("2", "经营期年均上网电量",
         fmt_number(v["average_generation"]), "MWh"),
        ("3", "项目总投资",
         fmt_number(v["total_investment"]), "万元"),
        ("4", "建设投资",
         fmt_number(v["static_investment"]), "万元"),
        ("5", "建设期利息",
         fmt_number(v["construction_interest"]), "万元"),
        ("6", "流动资金",
         fmt_number(v["working_capital"]), "万元"),
        ("7", "销售收入总额（不含增值税）",
         fmt_number(v["total_revenue"]), "万元"),
        ("8", "总成本费用",
         fmt_number(v["total_cost"]), "万元"),
        ("9", "销售税金附加总额",
         fmt_number(v["total_surcharge"]), "万元"),
        ("10", "利润总额",
         fmt_number(v["total_profit"]), "万元"),
        ("11", "项目投资回收期（所得税后）",
         payback_text, "年"),
        ("12", "全投资财务内部收益率（所得税前）",
         pct(v["project_irr_pre_tax"]), "%"),
        ("13", "全投资财务内部收益率（所得税后）",
         pct(v["project_irr_after_tax"]), "%"),
        ("14", "项目投资财务净现值（所得税后）",
         fmt_number(v["project_npv"]), "万元"),
        ("15", "资本金财务内部收益率",
         pct(v["equity_irr"]), "%"),
        ("16", "资本金财务净现值",
         fmt_number(v["equity_npv"]), "万元"),
        ("17", "总投资收益率（ROI）",
         pct(v["roi"]), "%"),
        ("18", "投资利税率",
         pct(v["investment_profit_tax_rate"]), "%"),
        ("19", "项目资本金净利润率（ROE）",
         pct(v["roe"]), "%"),
        ("20", "资产负债率（最大值）",
         pct(v["max_debt_asset_ratio"]), "%"),
        ("21", "盈亏平衡点（生产能力利用率）",
         pct(v["break_even"]), "%"),
        ("22", "经济增加值（EVA，现值合计）",
         fmt_number(v["eva"]), "万元"),
        ("23", "度电成本（LCOE）",
         fmt_number(v["lcoe"]), "元/kWh"),
    ]


st.markdown(
    """
    <div class="app-footer">
        南水北调 · 风电项目财务评价系统<br>
        测算结果用于项目分析与辅助决策，
        具体结论应结合完整基础资料复核
    </div>
    """,
    unsafe_allow_html=True,
)
