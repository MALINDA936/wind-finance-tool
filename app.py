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
    )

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
