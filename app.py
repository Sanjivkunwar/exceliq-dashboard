import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import io
import requests
import json
import re
from datetime import datetime

st.set_page_config(
    page_title="ExcelIQ — AI Dashboard",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── CSS ──────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&family=Playfair+Display:wght@700&display=swap');

html, body, [class*="css"] { font-family: 'DM Sans', sans-serif !important; }
.stApp { background: #f8fafc; }
.block-container { padding: 1.5rem 2rem !important; max-width: 100% !important; }

/* Sidebar */
[data-testid="stSidebar"] { background: #0D1B2A !important; }
[data-testid="stSidebar"] * { color: #94a3b8 !important; }
[data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3, [data-testid="stSidebar"] .stMarkdown p { color: #e2e8f0 !important; }
[data-testid="stSidebarNav"] { display: none; }

/* Upload zone */
[data-testid="stFileUploadDropzone"] {
    background: rgba(15,123,139,0.05) !important;
    border: 2px dashed #0F7B8B !important;
    border-radius: 12px !important;
}

/* KPI Cards */
.kpi-card {
    background: white;
    border-radius: 14px;
    padding: 20px 22px;
    box-shadow: 0 4px 24px rgba(13,27,42,0.08);
    border: 1px solid #e2e8f0;
    border-top: 4px solid #0F7B8B;
    margin-bottom: 4px;
    position: relative;
    overflow: hidden;
}
.kpi-card.gold { border-top-color: #C9930A; }
.kpi-card.red  { border-top-color: #C0392B; }
.kpi-card.green{ border-top-color: #12B981; }
.kpi-card.navy { border-top-color: #0D1B2A; }
.kpi-label { font-size: 11px; font-weight: 600; color: #94a3b8; text-transform: uppercase; letter-spacing: 0.8px; margin-bottom: 6px; }
.kpi-value { font-family: 'Playfair Display', serif; font-size: 26px; font-weight: 700; color: #0D1B2A; line-height: 1; }
.kpi-sub   { font-size: 11px; color: #94a3b8; margin-top: 4px; }
.kpi-icon  { position: absolute; right: 14px; top: 16px; font-size: 28px; opacity: 0.1; }

/* Section headers */
.section-header {
    font-family: 'Playfair Display', serif;
    font-size: 20px; font-weight: 700; color: #0D1B2A;
    margin: 1.5rem 0 0.25rem;
    padding-bottom: 8px;
    border-bottom: 2px solid #e2e8f0;
}
.section-sub { font-size: 13px; color: #94a3b8; margin-bottom: 1.2rem; }

/* Chat */
.chat-container {
    background: white;
    border-radius: 14px;
    border: 1px solid #e2e8f0;
    box-shadow: 0 4px 24px rgba(13,27,42,0.08);
    overflow: hidden;
    height: 600px;
    display: flex;
    flex-direction: column;
}
.chat-header {
    background: linear-gradient(135deg, #0D1B2A, #1A2E45);
    padding: 14px 18px;
    border-bottom: 2px solid #C9930A;
    display: flex; align-items: center; gap: 10px;
}
.chat-avatar { font-size: 22px; }
.chat-header-title { font-size: 14px; font-weight: 700; color: white; }
.chat-header-sub   { font-size: 10px; color: #94a3b8; }
.msg-user { background: linear-gradient(135deg,#0F7B8B,#0D1B2A); color:white; border-radius:12px 12px 2px 12px; padding:10px 14px; margin:4px 0; max-width:85%; margin-left:auto; font-size:13px; }
.msg-bot  { background:#f1f5f9; color:#1e293b; border-radius:12px 12px 12px 2px; padding:10px 14px; margin:4px 0; max-width:92%; font-size:13px; line-height:1.6; }
.msg-cmd  { background:rgba(18,185,129,0.08); border:1px solid rgba(18,185,129,0.25); color:#065f46; border-radius:8px; padding:6px 12px; margin:3px 0; font-size:11px; }
.msg-time { font-size:9px; color:#94a3b8; margin-top:2px; }

/* Insight box */
.insight-box {
    background: linear-gradient(135deg, #EFF8FF, #F0FFF4);
    border: 1px solid #BFDBFE;
    border-radius: 12px;
    padding: 16px 20px;
    margin-bottom: 16px;
}
.insight-box h4 { color: #1D4ED8; font-size: 13px; font-weight: 700; margin-bottom: 8px; }
.insight-box p  { color: #374151; font-size: 12px; line-height: 1.6; margin: 0; }

/* Buttons */
.stButton > button {
    background: rgba(15,123,139,0.08) !important;
    border: 1px solid rgba(15,123,139,0.4) !important;
    color: #0F7B8B !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    transition: all 0.15s !important;
}
.stButton > button:hover { background: rgba(15,123,139,0.18) !important; }

/* Tabs */
.stTabs [data-baseweb="tab-list"] { background: #0D1B2A !important; border-radius: 8px 8px 0 0; padding: 4px 8px 0; gap: 2px; }
.stTabs [data-baseweb="tab"] { color: #94a3b8 !important; font-size: 12px !important; font-weight: 600 !important; padding: 8px 16px !important; border-radius: 6px 6px 0 0 !important; }
.stTabs [aria-selected="true"] { background: rgba(201,147,10,0.2) !important; color: #F0B429 !important; }

/* Selectbox */
.stSelectbox > div > div { background: #1A2E45 !important; border-color: #0F7B8B !important; color: #e2e8f0 !important; }

/* Metric */
[data-testid="metric-container"] { background: white !important; border: 1px solid #e2e8f0 !important; border-radius: 12px !important; padding: 14px !important; }

/* Dataframe */
[data-testid="stDataFrame"] { border: 1px solid #e2e8f0 !important; border-radius: 10px !important; overflow: hidden !important; }

/* Scrollbar */
::-webkit-scrollbar { width: 4px; height: 4px; }
::-webkit-scrollbar-thumb { background: #cbd5e1; border-radius: 99px; }

.stAlert { border-radius: 10px !important; }
hr { border-color: #e2e8f0 !important; }
</style>
""", unsafe_allow_html=True)

# ── HELPERS ──────────────────────────────────────────────────────────────────
def fmt_big(n):
    try:
        n = float(n)
        if abs(n) >= 1e7: return f"₹{n/1e7:.2f} Cr"
        if abs(n) >= 1e5: return f"₹{n/1e5:.2f} L"
        if abs(n) >= 1e3: return f"{n/1e3:.1f}K"
        return f"{n:,.1f}"
    except: return str(n)

def fmt_num(n):
    try: return f"{float(n):,.0f}"
    except: return str(n)

def num_cols(df): return df.select_dtypes(include='number').columns.tolist()
def cat_cols(df): return df.select_dtypes(include=['object','category']).columns.tolist()
def date_cols(df): return df.select_dtypes(include=['datetime','datetimetz']).columns.tolist()

CHART_COLORS = ['#0F7B8B','#0D1B2A','#12B981','#C9930A','#C0392B','#7C3AED','#13A3B8','#F97316']

def chart_layout(title=""):
    return dict(
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family='DM Sans', color='#374151', size=12),
        title=dict(text=title, font=dict(size=13, color='#0D1B2A'), x=0),
        margin=dict(l=10, r=10, t=36, b=10),
        xaxis=dict(gridcolor='#f1f5f9', linecolor='#e2e8f0', tickfont=dict(size=11)),
        yaxis=dict(gridcolor='#f1f5f9', linecolor='#e2e8f0', tickfont=dict(size=11)),
        legend=dict(bgcolor='rgba(0,0,0,0)', font=dict(size=11)),
        colorway=CHART_COLORS,
        hoverlabel=dict(bgcolor='#0D1B2A', font=dict(color='white', size=11))
    )

def kpi_card(label, value, sub, color_class="", icon="📊"):
    st.markdown(f"""
    <div class="kpi-card {color_class}">
        <div class="kpi-icon">{icon}</div>
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-sub">{sub}</div>
    </div>""", unsafe_allow_html=True)

# ── SESSION STATE ─────────────────────────────────────────────────────────────
for key, val in {
    'df': None, 'fname': '', 'chat': [],
    'api_key': '', 'ai_filter': {}
}.items():
    if key not in st.session_state:
        st.session_state[key] = val

# ── SIDEBAR ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='padding:8px 0 20px'>
      <div style='font-family:Playfair Display,serif;font-size:22px;font-weight:700;color:white'>⚡ ExcelIQ</div>
      <div style='font-size:11px;color:#475569;letter-spacing:1px;text-transform:uppercase;margin-top:2px'>AI Analytics Platform</div>
    </div>""", unsafe_allow_html=True)

    st.markdown("**Upload Your Excel**")
    uploaded = st.file_uploader("", type=['xlsx','xls','csv'], label_visibility='collapsed')

    # API Key
    st.markdown("<div style='margin-top:20px'><b>Anthropic API Key</b></div>", unsafe_allow_html=True)
    st.caption("Get free key at console.anthropic.com")
    api_input = st.text_input("", type="password", placeholder="sk-ant-...", label_visibility='collapsed',
                               value=st.session_state.api_key)
    if api_input and api_input != st.session_state.api_key:
        st.session_state.api_key = api_input
        st.success("✅ Key saved!")

    df = st.session_state.df
    if df is not None:
        st.markdown("<hr>", unsafe_allow_html=True)
        st.markdown("**Filters**")
        filters = {}
        nc = num_cols(df)
        cc = cat_cols(df)

        for col in cc[:5]:
            opts = sorted(df[col].dropna().unique().tolist())
            if 2 <= len(opts) <= 40:
                sel = st.multiselect(col, opts, default=[], key=f'f_{col}')
                if sel: filters[col] = sel

        for col in nc[:3]:
            mn, mx = float(df[col].min()), float(df[col].max())
            if mn < mx:
                rng = st.slider(col, mn, mx, (mn, mx), key=f'f_{col}')
                if rng != (mn, mx): filters[col] = rng

        if filters or st.session_state.ai_filter:
            if st.button("🔄 Clear All Filters"):
                st.session_state.ai_filter = {}
                st.rerun()

        st.markdown("<hr>", unsafe_allow_html=True)
        st.markdown("**Quick Stats**")
        st.markdown(f"<div style='color:#94a3b8;font-size:12px'>Rows: <b style='color:white'>{len(df):,}</b></div>", unsafe_allow_html=True)
        st.markdown(f"<div style='color:#94a3b8;font-size:12px'>Columns: <b style='color:white'>{df.shape[1]}</b></div>", unsafe_allow_html=True)
        for col in nc[:2]:
            st.markdown(f"<div style='color:#94a3b8;font-size:12px'>{col}: <b style='color:#0F7B8B'>{fmt_big(df[col].sum())}</b></div>", unsafe_allow_html=True)
    else:
        filters = {}

# ── FILE LOADING ──────────────────────────────────────────────────────────────
if uploaded:
    file_hash = hash(uploaded.read())
    uploaded.seek(0)
    if st.session_state.get('_fhash') != file_hash:
        st.session_state['_fhash'] = file_hash
        with st.spinner("Reading your file..."):
            try:
                if uploaded.name.endswith('.csv'):
                    df = pd.read_csv(uploaded)
                else:
                    df = pd.read_excel(uploaded, engine='openpyxl')
                df = df.dropna(how='all').dropna(axis=1, how='all').reset_index(drop=True)
                # Try parse date columns
                for col in df.select_dtypes(include='object').columns:
                    try:
                        parsed = pd.to_datetime(df[col], infer_datetime_format=True, errors='coerce')
                        if parsed.notna().sum() / max(len(parsed),1) > 0.7:
                            df[col] = parsed
                    except: pass
                st.session_state.df = df
                st.session_state.fname = uploaded.name.rsplit('.',1)[0]
                st.session_state.chat = []
                st.session_state.ai_filter = {}
            except Exception as e:
                st.error(f"Could not read file: {e}")

# ── APPLY FILTERS ─────────────────────────────────────────────────────────────
def get_filtered_df():
    df = st.session_state.df
    if df is None: return None
    result = df.copy()
    all_filters = {**filters, **st.session_state.ai_filter}
    for col, val in all_filters.items():
        if col not in result.columns: continue
        if isinstance(val, list):
            if all(isinstance(v, str) for v in val):
                result = result[result[col].isin(val)]
            else:
                result = result[(result[col] >= val[0]) & (result[col] <= val[1])]
        elif isinstance(val, tuple):
            result = result[(result[col] >= val[0]) & (result[col] <= val[1])]
    return result.reset_index(drop=True)

# ── LANDING PAGE ──────────────────────────────────────────────────────────────
if st.session_state.df is None:
    st.markdown("""
    <div style='text-align:center;padding:60px 20px'>
      <div style='font-size:4rem;margin-bottom:16px'>⚡</div>
      <div style='font-family:Playfair Display,serif;font-size:3rem;font-weight:700;color:#0D1B2A;margin-bottom:12px'>
        Upload Excel.<br><span style='color:#0F7B8B'>Get Instant Insights.</span>
      </div>
      <div style='color:#64748b;font-size:16px;max-width:500px;margin:0 auto 40px;line-height:1.7'>
        Drop any Excel file → automatic KPIs, smart charts, and an AI analyst 
        that answers questions about your data in plain English.
      </div>
    </div>
    """, unsafe_allow_html=True)
    c1,c2,c3 = st.columns(3)
    for col, icon, title, desc in [
        (c1,'📊','Auto KPIs','Totals, averages, trends detected instantly'),
        (c2,'📈','Smart Charts','Bar, line, donut charts from your columns'),
        (c3,'🤖','AI Analyst','Ask anything — get answers + updated charts')
    ]:
        with col:
            st.markdown(f"""<div style='background:white;border:1px solid #e2e8f0;border-radius:14px;padding:24px;text-align:center;box-shadow:0 4px 16px rgba(0,0,0,0.06)'>
            <div style='font-size:2rem;margin-bottom:10px'>{icon}</div>
            <div style='font-weight:700;color:#0D1B2A;margin-bottom:6px'>{title}</div>
            <div style='font-size:13px;color:#64748b'>{desc}</div></div>""", unsafe_allow_html=True)
    st.stop()

# ── MAIN DASHBOARD ────────────────────────────────────────────────────────────
df_filtered = get_filtered_df()
fname = st.session_state.fname
nc = num_cols(df_filtered)
cc = cat_cols(df_filtered)
dc = date_cols(df_filtered)

# Header
col_h1, col_h2 = st.columns([4,2])
with col_h1:
    st.markdown(f"""
    <div style='padding:4px 0 16px'>
      <div style='font-family:Playfair Display,serif;font-size:24px;font-weight:700;color:#0D1B2A'>⚡ {fname}</div>
      <div style='font-size:12px;color:#94a3b8;margin-top:2px'>
        {len(df_filtered):,} rows · {df_filtered.shape[1]} columns · Updated {datetime.now().strftime('%d %b %Y, %H:%M')}
        {'· <span style="color:#C0392B">⚠ Filters active</span>' if (filters or st.session_state.ai_filter) else ''}
      </div>
    </div>""", unsafe_allow_html=True)
with col_h2:
    c1, c2 = st.columns(2)
    with c1:
        if st.button("🔄 Refresh"):
            st.session_state['_fhash'] = None
            st.rerun()
    with c2:
        csv = df_filtered.to_csv(index=False).encode()
        st.download_button("⬇ Export", csv, f"{fname}_export.csv", "text/csv")

st.markdown("---")

# ═══════════════════════════════════════════════════════
# TABS
# ═══════════════════════════════════════════════════════
tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview", "📈 Charts", "📋 Data Table", "🤖 AI Analyst"])

# ── TAB 1: OVERVIEW ──────────────────────────────────────────────────────────
with tab1:
    # Auto-generated insight
    if nc:
        top_col = nc[0]
        total = df_filtered[top_col].sum()
        avg = df_filtered[top_col].mean()
        mx = df_filtered[top_col].max()
        pct_complete = int((1 - df_filtered.isnull().mean().mean()) * 100)
        st.markdown(f"""
        <div class="insight-box">
          <h4>📌 Key Snapshot — {fname}</h4>
          <p>Dataset has <b>{len(df_filtered):,} records</b> across <b>{df_filtered.shape[1]} columns</b>.
          {'Top metric <b>' + top_col + '</b> totals <b>' + fmt_big(total) + '</b> with an average of <b>' + fmt_big(avg) + '</b> and a peak of <b>' + fmt_big(mx) + '</b>. ' if nc else ''}
          Data completeness is <b>{pct_complete}%</b>{'.' if nc else ''}
          {('<b>' + str(len(cc)) + ' categorical</b> and <b>' + str(len(nc)) + ' numeric</b> columns detected.') if cc else ''}
          </p>
        </div>""", unsafe_allow_html=True)

    # KPI Cards
    st.markdown('<div class="section-header">Key Metrics</div>', unsafe_allow_html=True)
    kpi_data = []
    kpi_data.append(("Total Records", f"{len(df_filtered):,}", f"{df_filtered.shape[1]} columns", "", "🗂️"))
    colors = ['', 'gold', 'green', 'navy', 'red', '']
    icons_list = ['📊', '📈', '✅', '🏷️', '⚡', '🔮']
    for i, col in enumerate(nc[:3]):
        s = df_filtered[col].dropna()
        kpi_data.append((f"Total {col}", fmt_big(s.sum()), f"avg {fmt_big(s.mean())} · max {fmt_big(s.max())}", colors[i+1], icons_list[i]))
    if cc:
        kpi_data.append((f"Unique {cc[0]}", f"{df_filtered[cc[0]].nunique():,}", "distinct categories", "gold", "🏷️"))
    pct = int((1 - df_filtered.isnull().mean().mean()) * 100)
    kpi_data.append(("Data Quality", f"{pct}%", "completeness", "green" if pct > 90 else "red", "✅" if pct > 90 else "⚠️"))

    cols_kpi = st.columns(min(len(kpi_data), 6))
    for i, (label, val, sub, cls, icon) in enumerate(kpi_data[:6]):
        with cols_kpi[i % len(cols_kpi)]:
            kpi_card(label, val, sub, cls, icon)

    # Quick charts
    st.markdown('<div class="section-header" style="margin-top:28px">Visualizations</div>', unsafe_allow_html=True)
    if nc and cc:
        row1c1, row1c2 = st.columns(2)
        # Bar chart
        with row1c1:
            grp = df_filtered.groupby(cc[0])[nc[0]].sum().nlargest(12).reset_index()
            fig = px.bar(grp, x=cc[0], y=nc[0], title=f"{nc[0]} by {cc[0]}",
                        color=nc[0], color_continuous_scale=['#E0F2FE','#0F7B8B','#0D1B2A'])
            fig.update_layout(**chart_layout())
            fig.update_traces(marker_line_width=0)
            fig.update_coloraxes(showscale=False)
            st.plotly_chart(fig, use_container_width=True)
        # Donut
        with row1c2:
            vc = df_filtered[cc[0]].value_counts().head(9)
            fig = px.pie(values=vc.values, names=vc.index, hole=0.55,
                        title=f"Distribution of {cc[0]}",
                        color_discrete_sequence=CHART_COLORS)
            fig.update_layout(**chart_layout())
            fig.update_traces(textfont_size=11)
            st.plotly_chart(fig, use_container_width=True)

        if dc:
            # Time series
            ts = df_filtered.groupby(dc[0])[nc[0]].sum().reset_index().sort_values(dc[0])
            fig = px.line(ts, x=dc[0], y=nc[0], title=f"{nc[0]} over Time",
                         color_discrete_sequence=['#0F7B8B'])
            fig.update_traces(line_width=2.5, fill='tozeroy', fillcolor='rgba(15,123,139,0.1)')
            fig.update_layout(**chart_layout())
            st.plotly_chart(fig, use_container_width=True)
        elif len(nc) >= 2:
            row2c1, row2c2 = st.columns(2)
            with row2c1:
                fig = px.scatter(df_filtered.head(500), x=nc[0], y=nc[1],
                                color=cc[0] if cc else None,
                                title=f"{nc[0]} vs {nc[1]}",
                                color_discrete_sequence=CHART_COLORS, opacity=0.7)
                fig.update_layout(**chart_layout())
                st.plotly_chart(fig, use_container_width=True)
            with row2c2:
                if len(cc) > 1:
                    grp2 = df_filtered.groupby(cc[1])[nc[0]].sum().nlargest(10).reset_index()
                    fig = px.bar(grp2, x=cc[1], y=nc[0], title=f"{nc[0]} by {cc[1]}",
                                color_discrete_sequence=['#C9930A'])
                    fig.update_layout(**chart_layout())
                    st.plotly_chart(fig, use_container_width=True)
    elif nc:
        fig = px.histogram(df_filtered, x=nc[0], title=f"Distribution of {nc[0]}",
                          color_discrete_sequence=['#0F7B8B'], nbins=30)
        fig.update_layout(**chart_layout())
        st.plotly_chart(fig, use_container_width=True)

# ── TAB 2: ALL CHARTS ────────────────────────────────────────────────────────
with tab2:
    st.markdown('<div class="section-header">All Charts</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Full visualisation of your dataset</div>', unsafe_allow_html=True)
    if not nc:
        st.info("No numeric columns found for charting.")
    else:
        # Controls
        ctl1, ctl2, ctl3 = st.columns(3)
        with ctl1:
            chart_type = st.selectbox("Chart Type", ["Bar","Line","Donut","Scatter","Histogram","Box Plot"])
        with ctl2:
            x_col = st.selectbox("X Axis / Category", cc + dc + nc) if (cc or dc) else st.selectbox("X", nc)
        with ctl3:
            y_col = st.selectbox("Y Axis / Value", nc) if nc else None

        color_col = None
        if cc: color_col = st.selectbox("Color by (optional)", ["None"] + cc)
        if color_col == "None": color_col = None

        if y_col:
            if chart_type == "Bar":
                if x_col in cc + dc:
                    grp = df_filtered.groupby(x_col)[y_col].sum().nlargest(20).reset_index()
                    fig = px.bar(grp, x=x_col, y=y_col, title=f"{y_col} by {x_col}",
                                color=y_col, color_continuous_scale=['#E0F2FE','#0F7B8B','#0D1B2A'])
                    fig.update_coloraxes(showscale=False)
                else:
                    fig = px.bar(df_filtered.head(50), x=x_col, y=y_col,
                                color=color_col, color_discrete_sequence=CHART_COLORS)
                fig.update_traces(marker_line_width=0)

            elif chart_type == "Line":
                data_l = df_filtered.sort_values(x_col) if x_col in dc else df_filtered
                if x_col in cc:
                    data_l = df_filtered.groupby(x_col)[y_col].sum().reset_index()
                fig = px.line(data_l, x=x_col, y=y_col, color=color_col,
                             color_discrete_sequence=CHART_COLORS)
                fig.update_traces(line_width=2.5)

            elif chart_type == "Scatter":
                fig = px.scatter(df_filtered.head(500), x=x_col, y=y_col, color=color_col,
                                color_discrete_sequence=CHART_COLORS, opacity=0.7)

            elif chart_type == "Histogram":
                fig = px.histogram(df_filtered, x=y_col, color=color_col,
                                  color_discrete_sequence=CHART_COLORS, nbins=30)

            elif chart_type == "Box Plot":
                fig = px.box(df_filtered, x=x_col if x_col in cc else None, y=y_col,
                            color=color_col, color_discrete_sequence=CHART_COLORS)

            elif chart_type == "Donut":
                if x_col in cc:
                    vc = df_filtered.groupby(x_col)[y_col].sum().nlargest(10)
                    fig = px.pie(values=vc.values, names=vc.index, hole=0.55,
                                color_discrete_sequence=CHART_COLORS)
                else:
                    vc = df_filtered[y_col].value_counts().head(10)
                    fig = px.pie(values=vc.values, names=vc.index, hole=0.55,
                                color_discrete_sequence=CHART_COLORS)

            fig.update_layout(**chart_layout(f"{chart_type}: {y_col}" + (f" by {x_col}" if x_col else "")))
            st.plotly_chart(fig, use_container_width=True)

        # Auto-generated grid of all key charts
        st.markdown("---")
        st.markdown("**Auto-Generated Chart Grid**")
        if nc and cc:
            g1, g2 = st.columns(2)
            for i, col in enumerate(nc[:4]):
                with [g1, g2][i % 2]:
                    grp = df_filtered.groupby(cc[0])[col].sum().nlargest(10).reset_index()
                    fig = px.bar(grp, x=cc[0], y=col, title=f"{col} by {cc[0]}",
                                color_discrete_sequence=[CHART_COLORS[i % len(CHART_COLORS)]])
                    fig.update_layout(**chart_layout())
                    fig.update_traces(marker_line_width=0)
                    st.plotly_chart(fig, use_container_width=True)

# ── TAB 3: DATA TABLE ────────────────────────────────────────────────────────
with tab3:
    st.markdown('<div class="section-header">Data Explorer</div>', unsafe_allow_html=True)
    t1, t2, t3 = st.columns([3,1,1])
    with t1:
        search = st.text_input("🔍 Search", placeholder="Type to search across all columns...", label_visibility='collapsed')
    with t2:
        page_size = st.selectbox("Rows", [25, 50, 100, 500], label_visibility='collapsed')
    with t3:
        sort_by = st.selectbox("Sort by", ["—"] + df_filtered.columns.tolist(), label_visibility='collapsed')

    display = df_filtered.copy()
    if search:
        mask = display.apply(lambda c: c.astype(str).str.contains(search, case=False, na=False))
        display = display[mask.any(axis=1)]
    if sort_by and sort_by != "—":
        display = display.sort_values(sort_by, ascending=st.checkbox("Ascending", True))

    st.caption(f"Showing {min(page_size, len(display)):,} of {len(display):,} rows")
    st.dataframe(display.head(page_size), use_container_width=True, height=420)

    e1, e2 = st.columns(2)
    with e1:
        st.download_button("⬇ Export CSV", display.to_csv(index=False).encode(), f"{fname}_export.csv", "text/csv", use_container_width=True)
    with e2:
        buf = io.BytesIO()
        with pd.ExcelWriter(buf, engine='openpyxl') as w:
            display.to_excel(w, index=False)
        st.download_button("⬇ Export Excel", buf.getvalue(), f"{fname}_export.xlsx",
                          "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", use_container_width=True)

# ── TAB 4: AI ANALYST ────────────────────────────────────────────────────────
with tab4:
    left_col, right_col = st.columns([3, 2])

    with right_col:
        st.markdown("""
        <div style='background:white;border:1px solid #e2e8f0;border-radius:12px;padding:18px;'>
          <div style='font-weight:700;color:#0D1B2A;margin-bottom:10px'>💡 Example Questions</div>
        </div>""", unsafe_allow_html=True)
        examples = [
            "Summarise this entire dataset",
            f"What are the top 10 by {nc[0] if nc else 'value'}?",
            f"Which {cc[0] if cc else 'category'} performs best?",
            "Find any outliers or anomalies",
            "What trends do you see?",
            "Give me a board-level summary",
            f"Compare {nc[0] if nc else 'values'} across categories",
        ]
        for ex in examples:
            if st.button(ex, key=f"ex_{ex}", use_container_width=True):
                st.session_state['_pending_q'] = ex
                st.rerun()

    with left_col:
        st.markdown("""
        <div class="chat-header" style="border-radius:12px 12px 0 0;">
          <span class="chat-avatar">🤖</span>
          <div>
            <div class="chat-header-title">AI Data Analyst</div>
            <div class="chat-header-sub">Powered by Claude · Updates dashboard live</div>
          </div>
        </div>""", unsafe_allow_html=True)

        # Messages
        msgs_html = '<div style="background:white;border:1px solid #e2e8f0;border-top:none;padding:14px;height:400px;overflow-y:auto;border-radius:0;">'
        if not st.session_state.chat:
            msgs_html += f'<div class="msg-bot">👋 Hello! I\'m your AI analyst for <b>{fname}</b>.<br><br>I can see {len(df_filtered):,} rows with columns: <b>{", ".join(df_filtered.columns[:6].tolist())}{"..." if len(df_filtered.columns)>6 else ""}</b><br><br>Ask me anything!</div>'
        for m in st.session_state.chat:
            cls = "msg-user" if m['role'] == 'user' else ("msg-cmd" if m.get('is_cmd') else "msg-bot")
            msgs_html += f'<div class="{cls}">{m["content"]}</div>'
            if m.get('time'): msgs_html += f'<div class="msg-time">{m["time"]}</div>'
        msgs_html += '</div>'
        st.markdown(msgs_html, unsafe_allow_html=True)

        # Input
        with st.form("chat_form", clear_on_submit=True):
            fi1, fi2 = st.columns([5,1])
            with fi1:
                user_q = st.text_input("", placeholder="Ask anything about your data...", label_visibility='collapsed')
            with fi2:
                submitted = st.form_submit_button("Send ➤", use_container_width=True)

        # Handle pending question from example buttons
        if st.session_state.get('_pending_q'):
            user_q = st.session_state.pop('_pending_q')
            submitted = True

        if submitted and user_q:
            if not st.session_state.api_key:
                st.error("⚠️ Please enter your Anthropic API key in the sidebar first. Get it free at console.anthropic.com")
            else:
                st.session_state.chat.append({'role': 'user', 'content': user_q, 'time': datetime.now().strftime('%H:%M')})

                # Build context
                nc2 = num_cols(df_filtered)
                cc2 = cat_cols(df_filtered)
                summary = f"Dataset: '{fname}' | {len(df_filtered):,} rows | {df_filtered.shape[1]} columns\n"
                summary += f"Numeric: {nc2}\nCategorical: {cc2}\nDates: {date_cols(df_filtered)}\n"
                for col in nc2[:4]:
                    s = df_filtered[col].dropna()
                    summary += f"{col}: total={fmt_big(s.sum())}, avg={fmt_big(s.mean())}, min={fmt_big(s.min())}, max={fmt_big(s.max())}\n"
                for col in cc2[:3]:
                    top = df_filtered[col].value_counts().head(6)
                    summary += f"{col} top: {dict(zip(top.index, top.values))}\n"
                summary += f"\nSample (3 rows):\n{df_filtered.head(3).to_string()}"

                system = f"""You are a senior data analyst AI for an executive analytics dashboard.

DATA:
{summary}

Rules:
1. Answer with REAL numbers from data. Be specific and concise (3-5 sentences).
2. Use bold for key numbers. 
3. Always highlight the most important insight.
4. If filtering makes sense, say "I've filtered to show X" clearly.

After your answer, output EXACTLY this JSON block:
```json
{{"filter_col": "column_name_or_null", "filter_val": "value_or_null", "filter_type": "exact|contains|min|max|none"}}
```
Use null when no filter needed."""

                messages = [{'role': m['role'], 'content': m['content']}
                           for m in st.session_state.chat[-8:] if not m.get('is_cmd')]

                with st.spinner("Thinking..."):
                    try:
                        resp = requests.post(
                            'https://api.anthropic.com/v1/messages',
                            headers={'Content-Type': 'application/json',
                                    'x-api-key': st.session_state.api_key,
                                    'anthropic-version': '2023-06-01'},
                            json={'model': 'claude-sonnet-4-20250514', 'max_tokens': 800,
                                 'system': system, 'messages': messages},
                            timeout=30
                        )
                        data = resp.json()
                        if not resp.ok:
                            raise Exception(data.get('error', {}).get('message', f'HTTP {resp.status_code}'))

                        raw = data['content'][0]['text']

                        # Parse filter command
                        jmatch = re.search(r'```json\s*([\s\S]*?)```', raw)
                        display_text = re.sub(r'```json[\s\S]*?```', '', raw).strip()
                        display_html = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', display_text).replace('\n', '<br>')

                        st.session_state.chat.append({
                            'role': 'assistant', 'content': display_html,
                            'time': datetime.now().strftime('%H:%M')
                        })

                        if jmatch:
                            try:
                                cmd = json.loads(jmatch.group(1))
                                col = cmd.get('filter_col')
                                val = cmd.get('filter_val')
                                ftype = cmd.get('filter_type', 'none')
                                if col and val and ftype != 'none' and col in df_filtered.columns:
                                    if ftype == 'exact':
                                        st.session_state.ai_filter[col] = [str(val)]
                                        st.session_state.chat.append({'role': 'assistant', 'content': f"⚡ Filter applied: {col} = {val}", 'is_cmd': True})
                                    elif ftype == 'contains':
                                        mask = df_filtered[col].astype(str).str.contains(str(val), case=False, na=False)
                                        st.session_state.ai_filter[col] = df_filtered[col][mask].unique().tolist()
                                        st.session_state.chat.append({'role': 'assistant', 'content': f"⚡ Filter applied: {col} contains '{val}'", 'is_cmd': True})
                                    elif ftype == 'min':
                                        st.session_state.ai_filter[col] = (float(val), float(df_filtered[col].max()))
                                        st.session_state.chat.append({'role': 'assistant', 'content': f"⚡ Filter applied: {col} ≥ {val}", 'is_cmd': True})
                                    elif ftype == 'max':
                                        st.session_state.ai_filter[col] = (float(df_filtered[col].min()), float(val))
                                        st.session_state.chat.append({'role': 'assistant', 'content': f"⚡ Filter applied: {col} ≤ {val}", 'is_cmd': True})
                            except Exception as je:
                                pass

                    except Exception as e:
                        st.session_state.chat.append({'role': 'assistant', 'content': f"❌ Error: {str(e)}", 'time': datetime.now().strftime('%H:%M')})

                st.rerun()

        if st.session_state.chat:
            if st.button("🗑️ Clear Chat"):
                st.session_state.chat = []
                st.session_state.ai_filter = {}
                st.rerun()
