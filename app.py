"""Local Streamlit view of a single illustrative F-07 peak."""

import plotly.graph_objects as go
import streamlit as st

from saanjh.config import DEMO, FEEDER, LABEL, RESERVE_PCT, WINDOW, ZONE
from saanjh.scenario import baseline, simulate, snapshot_csv

SAMPLE = "H-0001"
st.set_page_config(page_title="SAANJH · Feeder Flex Console", layout="wide")
st.markdown(
    """
<style>
.block-container {padding-top: 2.6rem; padding-bottom: 2rem}
[data-testid="stMetricValue"] {font-size:clamp(1.1rem, 1.95vw, 2rem); font-weight:650}
[data-testid="stMetricLabel"] p {font-size:0.92rem}
h1 {letter-spacing:-.04em}
</style>
""",
    unsafe_allow_html=True,
)


def power(kw):
    return f"{kw:,.1f} kW"


def change_skip(skipped):
    st.session_state.sample_skip = skipped


def clamp_skips():
    state = st.session_state
    state.skip_count = min(state.get("skip_count", 0), state.enrolled)


def chart(samples, r):
    times = [s.time for s in samples]
    fig = go.Figure()
    fig.add_scatter(
        x=times,
        y=[s.kw for s in samples],
        mode="lines+markers",
        name="Baseline",
        line=dict(color="#22496B", width=3),
        marker=dict(size=6),
        hovertemplate="%{x} · %{y:,.0f} kW<extra>Baseline</extra>",
    )
    fig.add_scatter(
        x=times,
        y=[r.limit_kw] * len(times),
        mode="lines",
        name=f"Limit · {r.limit_kw:,} kW",
        line=dict(color="#B35A20", width=2, dash="dash"),
        hoverinfo="skip",
    )
    color = "#B23B26" if r.remaining_kw else "#007363"
    fig.add_scatter(
        x=[r.time],
        y=[r.after_kw],
        mode="markers",
        name="After dispatch",
        marker=dict(color=color, size=15, symbol="diamond", line=dict(color="white", width=2)),
        hovertemplate="%{x} · %{y:,.1f} kW<extra>Calculated</extra>",
    )
    fig.add_annotation(
        x=r.time,
        y=r.after_kw,
        text=f"After · {power(r.after_kw)}",
        ax=0,
        ay=70,
        bgcolor=color,
        font=dict(color="white", size=13),
        borderpad=6,
        arrowcolor=color,
        arrowwidth=1.5,
        standoff=10,
    )
    fig.update_layout(
        height=330,
        margin=dict(l=0, r=25, t=15, b=0),
        legend=dict(orientation="h", y=1.04, x=0, yanchor="bottom"),
        xaxis=dict(type="category", tickvals=times[::2], showgrid=False),
        yaxis=dict(title="Feeder demand (kW)", tickformat=",", gridcolor="#DDE6E6"),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#224052"),
    )
    return fig


with st.sidebar:
    st.caption("SAANJH   /   TEAM PHOENIX")
    st.header("Participation")
    st.caption(LABEL)
    enrolled = st.radio(
        "Enrolled homes",
        [350, 700, 1000],
        index=1,
        horizontal=True,
        key="enrolled",
        on_change=clamp_skips,
    )
    skips = st.number_input(
        "Skip count",
        min_value=0,
        max_value=enrolled,
        step=1,
        key="skip_count",
        help="Counted from the highest ID down. The household preview adds one unique skip unless all have skipped.",
    )
    charge = st.slider("Starting charge", 0, 100, 100, format="%d%%", key="charge")
    st.divider()
    st.markdown("**Eligibility window**")
    st.write(f"{WINDOW} · 90 minutes")
    st.caption(
        "Each home runs its own 0.30 kW load from a 1.8 kWh battery at 85% inverter efficiency. Each must retain at least 60% charge."
    )
    st.caption("No grid export or transfers between homes.")

samples = baseline(DEMO)
extra = [SAMPLE] if st.session_state.get("sample_skip", False) else []
r = simulate(samples, enrolled=enrolled, skip_count=skips, charge_pct=charge, extra_skips=extra)

st.caption(f"{LABEL}   /   {FEEDER}   /   11 kV   /   2,000 homes plus shops   /   {ZONE}")
st.title("Feeder Flex Console")
st.write(
    f"At **{r.time}**, baseline demand reaches **{r.peak_kw:,} kW** against a **{r.limit_kw:,} kW** feeder limit."
)
if r.remaining_kw:
    if r.skipped == r.enrolled:
        reason = "Every enrolled home skipped."
    elif not r.eligible:
        reason = f"Starting at {charge}% would leave less than {RESERVE_PCT}% charge after 90 minutes."
    else:
        reason = f"Only {r.eligible:,} homes qualify after {r.skipped:,} skips. Their combined load falls short of the required relief."
    st.warning(f"**{power(r.remaining_kw)} over the limit.** {reason}")
else:
    st.success(
        f"**Within the limit at {r.time}.** The calculated peak leaves {power(r.limit_kw - r.after_kw)} of headroom."
    )

for columns in [
    [
        ("Peak after dispatch", power(r.after_kw)),
        ("Remaining overload", power(r.remaining_kw)),
        ("Homes selected", f"{len(r.selected):,}"),
    ],
    [
        ("Required", power(r.required_kw)),
        ("Available", power(r.available_kw)),
        ("Dispatched", power(r.dispatched_kw)),
    ],
]:
    for col, (label, value) in zip(st.columns(3), columns, strict=True):
        col.metric(label, value, border=True)

left, right = st.columns([2.1, 1], gap="large")
with left:
    st.subheader("Evening demand")
    st.plotly_chart(
        chart(samples, r), theme=None, width="stretch", config={"displayModeBar": False}
    )
    st.caption(
        "The diamond shows one calculated peak. The line is the original half-hourly baseline. No other time has been adjusted."
    )
    st.download_button(
        "Download peak snapshot · CSV",
        snapshot_csv(r),
        file_name="F07_illustrative_simulation.csv",
        mime="text/csv",
    )
with right:
    st.subheader("Household preview")
    with st.container(border=True):
        st.caption(f"{SAMPLE}   /   Offline notification")
        st.write(
            f"Tonight, {WINDOW}, your battery could power your essential loads. You can skip this event."
        )
        if skips == enrolled:
            st.info("All homes are already counted as skipped.")
        if extra:
            st.button("Undo my skip", key="undo", on_click=change_skip, args=(False,))
        else:
            st.button(
                "Skip tonight",
                key="skip",
                type="primary",
                on_click=change_skip,
                args=(True,),
                disabled=skips == enrolled,
            )
        status = (
            "Skipped"
            if extra or skips == enrolled
            else ("Selected" if SAMPLE in r.selected else "Not selected")
        )
        st.caption(
            f"{SAMPLE} · {status}  |  {r.skipped:,} unique skips  |  {r.eligible:,} eligible"
        )
    st.metric(
        "Lowest projected charge", f"{r.lowest_pct:.2f}%" if r.lowest_pct is not None else "—"
    )
    if r.battery_kwh_per_selected_home is not None:
        st.caption(
            f"90-minute eligibility check · {r.battery_kwh_per_selected_home:.4f} kWh per selected battery."
        )
    else:
        st.caption("No homes selected. No battery draw is projected.")

st.divider()
st.caption(
    f"{LABEL} · Calculations only. No meter verification, hardware control, messages or credits. This demo cannot establish electrical safety, approval or outage prevention."
)
