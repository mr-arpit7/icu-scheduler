import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from simulation import (
    make_workload,
    recommend_policy,
    run_all_policies,
    run_robustness,
)

BG_COLOR = "#0B1020"
CARD_COLOR = "#141B2F"
TEXT_COLOR = "#E8ECF5"
MUTED_COLOR = "#B4C0D8"
ALARM_COLOR = "#FF4D6D"
MONITOR_COLOR = "#2DD4BF"
DASHBOARD_COLOR = "#8B7CF6"
BORDER_COLOR = "#24304F"
ROW_HIGHLIGHT = "#172C3D"
CELL_BEST_BG = "#1C4548"

DEFAULT_PROCS = 200
DEFAULT_GAP = 700
DEFAULT_SEED = 1
DEFAULT_Q1 = 50
DEFAULT_Q2 = 100
DEFAULT_Q3 = 300
DEFAULT_DEADLINE = 1000
WINDOW_MS = 10000

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
plt.rcParams["text.color"] = TEXT_COLOR
plt.rcParams["axes.labelcolor"] = TEXT_COLOR
plt.rcParams["xtick.color"] = TEXT_COLOR
plt.rcParams["ytick.color"] = TEXT_COLOR

st.set_page_config(
    page_title="ICU Scheduling Monitor",
    page_icon="🏥",
    layout="wide",
)

CUSTOM_CSS = """
<style>
.stApp {
    background-color: #0B1020;
    color: #E8ECF5;
}
.block-container {
    padding-top: 1.6rem;
    padding-bottom: 1.8rem;
    max-width: 1280px;
}
section[data-testid="stSidebar"] {
    background-color: #141B2F;
    border-right: 1px solid #24304F;
}
section[data-testid="stSidebar"] .block-container {
    padding-top: 0.5rem;
    padding-bottom: 0.5rem;
}
section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
    gap: 0.35rem;
}
button[kind="primary"] {
    color: #0B1020 !important;
    font-weight: 700 !important;
}
button[kind="primary"] p {
    color: #0B1020 !important;
    font-weight: 700 !important;
}
.header-box {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 12px;
    padding-bottom: 14px;
    margin-bottom: 14px;
    border-bottom: 1px solid #24304F;
}
.header-title {
    color: #E8ECF5;
    font-size: 2rem;
    font-weight: 800;
    margin: 0;
    line-height: 1.15;
}
.header-desc {
    color: #B4C0D8;
    font-size: 0.96rem;
    margin: 4px 0 0 0;
}
.badge {
    display: inline-block;
    padding: 8px 14px;
    border-radius: 999px;
    font-size: 0.85rem;
    font-weight: 700;
    white-space: nowrap;
}
.badge-ok {
    background-color: #122E32;
    color: #2DD4BF;
    border: 1px solid #2DD4BF;
}
.badge-bad {
    background-color: #341724;
    color: #FF4D6D;
    border: 1px solid #FF4D6D;
}
.badge-ready {
    background-color: #1E2440;
    color: #B4C0D8;
    border: 1px solid #354266;
}
.hero-card {
    background-color: #141B2F;
    border: 1px solid #2DD4BF;
    border-radius: 14px;
    padding: 20px 24px;
    margin-bottom: 16px;
}
.hero-card-bad {
    background-color: #141B2F;
    border: 1px solid #FF4D6D;
    border-radius: 14px;
    padding: 20px 24px;
    margin-bottom: 16px;
}
.hero-label {
    color: #2DD4BF;
    font-size: 0.8rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    margin-bottom: 4px;
}
.hero-label-bad {
    color: #FF4D6D;
    font-size: 0.8rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    margin-bottom: 4px;
}
.hero-title {
    color: #E8ECF5;
    font-size: 1.9rem;
    font-weight: 800;
    margin: 0 0 8px 0;
}
.hero-reason {
    color: #D6DDEF;
    font-size: 0.98rem;
    line-height: 1.5;
    margin: 0;
}
.metric-card {
    background-color: #141B2F;
    border: 1px solid #24304F;
    border-radius: 14px;
    padding: 16px 18px;
    min-height: 112px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    margin-bottom: 14px;
}
.metric-label {
    color: #B4C0D8;
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    margin-bottom: 8px;
}
.metric-value {
    color: #E8ECF5;
    font-size: 1.9rem;
    font-weight: 800;
    line-height: 1.1;
}
.metric-note {
    color: #9AA6C1;
    font-size: 0.78rem;
    margin-top: 6px;
}
.welcome-card {
    background-color: #141B2F;
    border: 1px solid #24304F;
    border-radius: 14px;
    padding: 26px 28px;
    margin-top: 10px;
    margin-bottom: 16px;
}
.welcome-title {
    color: #E8ECF5;
    font-size: 1.35rem;
    font-weight: 700;
    margin: 0 0 10px 0;
}
.welcome-text {
    color: #D6DDEF;
    font-size: 0.98rem;
    line-height: 1.55;
    margin: 0 0 16px 0;
}
.dot {
    display: inline-block;
    width: 10px;
    height: 10px;
    border-radius: 50%;
    margin-right: 6px;
}
.legend-note {
    color: #B4C0D8;
    font-size: 0.85rem;
    margin-bottom: 8px;
}
.sidebar-group {
    color: #2DD4BF;
    font-size: 0.76rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    margin: 6px 0 0 0;
}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def reset_defaults():
    st.session_state["in_procs"] = DEFAULT_PROCS
    st.session_state["in_gap"] = DEFAULT_GAP
    st.session_state["in_seed"] = DEFAULT_SEED
    st.session_state["in_q1"] = DEFAULT_Q1
    st.session_state["in_q2"] = DEFAULT_Q2
    st.session_state["in_q3"] = DEFAULT_Q3
    st.session_state["in_deadline"] = DEFAULT_DEADLINE


def init_input_defaults():
    defaults = {
        "in_procs": DEFAULT_PROCS,
        "in_gap": DEFAULT_GAP,
        "in_seed": DEFAULT_SEED,
        "in_q1": DEFAULT_Q1,
        "in_q2": DEFAULT_Q2,
        "in_q3": DEFAULT_Q3,
        "in_deadline": DEFAULT_DEADLINE,
    }
    for key in defaults:
        if key not in st.session_state:
            st.session_state[key] = defaults[key]


def render_header(winner, deadline):
    if "results" not in st.session_state:
        badge_html = "<span class='badge badge-ready'>READY TO SIMULATE</span>"
    elif winner is not None:
        badge_html = (
            "<span class='badge badge-ok'>MEETS DEADLINE &bull; &le; "
            + str(deadline)
            + " ms</span>"
        )
    else:
        badge_html = (
            "<span class='badge badge-bad'>MISSES DEADLINE &bull; &gt; "
            + str(deadline)
            + " ms</span>"
        )

    html = (
        "<div class='header-box'>"
        "<div>"
        "<h1 class='header-title'>ICU Scheduling Monitor</h1>"
        "<p class='header-desc'>Compare CPU scheduling policies to keep critical patient alarms within the deadline.</p>"
        "</div>"
        "<div>" + badge_html + "</div>"
        "</div>"
    )
    st.markdown(html, unsafe_allow_html=True)


def metric_card(label, value, color="#E8ECF5", note=""):
    note_html = ""
    if note != "":
        note_html = "<div class='metric-note'>" + note + "</div>"
    html = (
        "<div class='metric-card' style='border-top: 3px solid " + color + ";'>"
        "<div class='metric-label'>" + label + "</div>"
        "<div class='metric-value' style='color:" + color + ";'>" + value + "</div>"
        + note_html
        + "</div>"
    )
    st.markdown(html, unsafe_allow_html=True)


def style_axes(fig, ax):
    fig.patch.set_facecolor(BG_COLOR)
    ax.set_facecolor(CARD_COLOR)
    ax.tick_params(colors=TEXT_COLOR, labelsize=9.5, length=0)
    ax.xaxis.label.set_color(MUTED_COLOR)
    ax.yaxis.label.set_color(MUTED_COLOR)
    ax.title.set_color(TEXT_COLOR)
    ax.title.set_fontsize(11.5)
    ax.title.set_fontweight("bold")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_color(BORDER_COLOR)
    ax.spines["bottom"].set_linewidth(1.0)
    ax.grid(False)


def make_bar_chart(labels, values, title, ylabel, colors, deadline=None, suffix="", width=6.2, height=3.1):
    fig, ax = plt.subplots(figsize=(width, height))
    style_axes(fig, ax)
    bars = ax.bar(labels, values, color=colors, width=0.58, edgecolor="none", zorder=3)
    ax.set_title(title, pad=14, loc="left")
    ax.set_ylabel(ylabel, fontsize=9)
    ax.tick_params(axis="x", labelsize=8.8)
    ax.tick_params(axis="y", labelsize=8.5)
    plt.xticks(rotation=18, ha="right")

    top = max(values) if len(values) > 0 else 1
    if deadline is not None and deadline > top:
        top = deadline
    ax.set_ylim(0, top * 1.22)

    if deadline is not None:
        line = ax.axhline(
            deadline,
            color=ALARM_COLOR,
            linestyle="--",
            linewidth=2.0,
            zorder=2,
            label="Deadline (" + str(deadline) + " ms)",
        )
        leg = ax.legend(
            handles=[line],
            loc="upper right",
            bbox_to_anchor=(1.0, 1.16),
            frameon=False,
            fontsize=8.8,
        )
        for text in leg.get_texts():
            text.set_color(ALARM_COLOR)
            text.set_fontweight("bold")

    for bar in bars:
        height_val = bar.get_height()
        label_text = str(height_val) + suffix
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            height_val + (top * 0.025),
            label_text,
            ha="center",
            va="bottom",
            color=TEXT_COLOR,
            fontsize=8.5,
            fontweight="bold",
            zorder=5,
            bbox=dict(facecolor=CARD_COLOR, edgecolor="none", pad=1.2, alpha=0.9),
        )

    fig.tight_layout(pad=1.0)
    return fig


def make_timeline_chart(timeline, policy_name, start_ms, window_ms=WINDOW_MS):
    end_ms = start_ms + window_ms
    fig, ax = plt.subplots(figsize=(10.6, 3.2))
    style_axes(fig, ax)
    ax.spines["left"].set_visible(False)

    y_map = {"alarm": 2, "monitor": 1, "dashboard": 0}
    color_map = {
        "alarm": ALARM_COLOR,
        "monitor": MONITOR_COLOR,
        "dashboard": DASHBOARD_COLOR,
    }

    # Subtle lane guide lines so the three separate rows read clearly
    for y in [0, 1, 2]:
        ax.axhline(y, color=BORDER_COLOR, linewidth=0.6, alpha=0.5, zorder=0)

    for seg in timeline:
        if seg["end"] <= start_ms:
            continue
        if seg["start"] >= end_ms:
            break
        s = max(seg["start"], start_ms)
        e = min(seg["end"], end_ms)
        width = e - s
        if width <= 0:
            continue
        kind = seg["kind"]
        ax.barh(
            y_map[kind],
            width,
            left=s,
            height=0.56,
            color=color_map[kind],
            edgecolor=BG_COLOR,
            linewidth=0.35,
            zorder=3,
        )

    ax.set_yticks([0, 1, 2])
    ax.set_yticklabels(["Dashboard (P3)", "Monitor (P2)", "Alarm (P1)"], fontsize=10, fontweight="bold")
    ax.set_ylim(-0.55, 2.6)
    ax.set_xlim(start_ms, end_ms)
    ax.set_xlabel("Time (ms)", fontsize=9.5)
    start_s = round(start_ms / 1000, 1)
    end_s = round(end_ms / 1000, 1)
    ax.set_title(
        policy_name + " Timeline (" + str(start_s) + " s to " + str(end_s) + " s)",
        pad=12,
        loc="left",
    )

    handles = [
        mpatches.Patch(color=ALARM_COLOR, label="Alarm (P1)"),
        mpatches.Patch(color=MONITOR_COLOR, label="Monitor (P2)"),
        mpatches.Patch(color=DASHBOARD_COLOR, label="Dashboard (P3)"),
    ]
    leg = ax.legend(
        handles=handles,
        loc="upper right",
        bbox_to_anchor=(1.0, 1.15),
        ncol=3,
        frameon=False,
        fontsize=9,
    )
    for text in leg.get_texts():
        text.set_color(TEXT_COLOR)

    fig.tight_layout(pad=1.0)
    return fig


def style_comparison_table(df, rec_policy):
    best_is_low = [
        "Avg Wait (ms)",
        "Turnaround (ms)",
        "Avg Resp (ms)",
        "Max Alarm (ms)",
        "Late Alarms",
    ]
    best_is_high = ["CPU Util (%)"]

    best_values = {}
    for col in best_is_low:
        best_values[col] = df[col].min()
    for col in best_is_high:
        best_values[col] = df[col].max()

    def style_row(row):
        styles = []
        is_rec = rec_policy is not None and row["Policy"] == rec_policy
        for col in df.columns:
            bg = ""
            fg = TEXT_COLOR
            weight = "normal"

            if is_rec:
                bg = ROW_HIGHLIGHT
                weight = "bold"

            if col in best_values and row[col] == best_values[col]:
                bg = CELL_BEST_BG
                fg = MONITOR_COLOR
                weight = "bold"

            if bg != "":
                styles.append(
                    "background-color: " + bg + "; color: " + fg + "; font-weight: " + weight + ";"
                )
            else:
                styles.append("color: " + fg + "; font-weight: " + weight + ";")
        return styles

    return df.style.apply(style_row, axis=1).format({"CPU Util (%)": "{:.1f}"})


def run_and_store(num_procs, mean_gap, seed, quanta, deadline):
    procs = make_workload(num_procs, seed, mean_gap)
    results = run_all_policies(procs, quanta, deadline)
    winner, reason = recommend_policy(results, deadline)
    robustness = run_robustness(num_procs, mean_gap, quanta, deadline)

    st.session_state["procs"] = procs
    st.session_state["results"] = results
    st.session_state["winner"] = winner
    st.session_state["reason"] = reason
    st.session_state["robustness"] = robustness
    st.session_state["settings"] = {
        "num_procs": num_procs,
        "mean_gap": mean_gap,
        "seed": seed,
        "quanta": quanta,
        "deadline": deadline,
    }
    st.session_state["timeline_start"] = 0


def nice_policy_name(name):
    if name == "Preemptive":
        return "Preemptive Priority"
    return name


init_input_defaults()

st.sidebar.markdown("#### Simulation Controls")

st.sidebar.markdown("<div class='sidebar-group'>Workload</div>", unsafe_allow_html=True)
num_procs = st.sidebar.number_input(
    "Number of processes",
    min_value=20,
    max_value=1000,
    step=10,
    key="in_procs",
    help="Total ICU processes (alarms, monitors, dashboards) to generate.",
)
mean_gap = st.sidebar.number_input(
    "Mean arrival gap (ms)",
    min_value=100,
    max_value=3000,
    step=50,
    key="in_gap",
    help="Average time between new process arrivals.",
)
seed = st.sidebar.number_input(
    "Random seed",
    min_value=0,
    max_value=9999,
    step=1,
    key="in_seed",
    help="Use the same seed to repeat the exact same workload.",
)

st.sidebar.markdown("<div class='sidebar-group'>Round Robin</div>", unsafe_allow_html=True)
q1 = st.sidebar.number_input(
    "Quantum 1 (ms)",
    min_value=10,
    max_value=1000,
    step=10,
    key="in_q1",
    help="First time slice tested for Round Robin.",
)
q2 = st.sidebar.number_input(
    "Quantum 2 (ms)",
    min_value=10,
    max_value=1000,
    step=10,
    key="in_q2",
    help="Second time slice tested for Round Robin.",
)
q3 = st.sidebar.number_input(
    "Quantum 3 (ms)",
    min_value=10,
    max_value=1000,
    step=10,
    key="in_q3",
    help="Third time slice tested for Round Robin.",
)

st.sidebar.markdown("<div class='sidebar-group'>Deadline</div>", unsafe_allow_html=True)
deadline = st.sidebar.number_input(
    "Alarm deadline (ms)",
    min_value=100,
    max_value=5000,
    step=50,
    key="in_deadline",
    help="Maximum allowed delay before a critical alarm starts running.",
)

run_sidebar = st.sidebar.button("Run simulation", type="primary", use_container_width=True)
st.sidebar.button("Reset to defaults", on_click=reset_defaults, use_container_width=True)

active_deadline = int(deadline)
if "settings" in st.session_state:
    active_deadline = st.session_state["settings"]["deadline"]

render_header(st.session_state.get("winner"), active_deadline)

run_main = False
if "results" not in st.session_state:
    st.markdown(
        "<div class='welcome-card'>"
        "<div class='welcome-title'>Welcome to the ICU Scheduling Monitor</div>"
        "<p class='welcome-text'>"
        "This simulator compares FCFS, SJF, Priority, Preemptive Priority, and three Round Robin policies "
        "using a synthetic ICU workload. Set your parameters in the sidebar and click "
        "<strong>Run simulation</strong> to find the safest policy for critical alarms."
        "</p>"
        "<p class='welcome-text' style='margin-bottom:0;'>"
        "<span class='dot' style='background:#FF4D6D;'></span><strong>Alarm</strong> (Priority 1, 15%, 20–100 ms) &nbsp;&nbsp;&nbsp; "
        "<span class='dot' style='background:#2DD4BF;'></span><strong>Monitor</strong> (Priority 2, 60%, 100–500 ms) &nbsp;&nbsp;&nbsp; "
        "<span class='dot' style='background:#8B7CF6;'></span><strong>Dashboard</strong> (Priority 3, 25%, 500–2000 ms)"
        "</p>"
        "</div>",
        unsafe_allow_html=True,
    )
    btn_col, spacer_col = st.columns([1, 3])
    with btn_col:
        run_main = st.button("Run simulation", type="primary", key="run_welcome", use_container_width=True)

if run_sidebar or run_main:
    quanta = [int(q1), int(q2), int(q3)]
    with st.spinner("Running simulation across all 7 policies and seeds 1 to 10..."):
        run_and_store(int(num_procs), int(mean_gap), int(seed), quanta, int(deadline))
    st.rerun()

if "results" not in st.session_state:
    st.stop()

procs = st.session_state["procs"]
results = st.session_state["results"]
winner = st.session_state["winner"]
reason = st.session_state["reason"]
robustness = st.session_state["robustness"]
active = st.session_state["settings"]
rec_name = winner["policy"] if winner is not None else None

tab_overview, tab_compare, tab_timeline, tab_workload, tab_robust = st.tabs(
    ["Overview", "Comparison", "Timeline", "Workload", "Robustness"]
)

with tab_overview:
    if winner is not None:
        st.markdown(
            "<div class='hero-card'>"
            "<div class='hero-label'>Recommended Policy</div>"
            "<div class='hero-title'>" + nice_policy_name(winner["policy"]) + "</div>"
            "<p class='hero-reason'>" + reason + "</p>"
            "</div>",
            unsafe_allow_html=True,
        )
        chosen = winner
    else:
        st.markdown(
            "<div class='hero-card-bad'>"
            "<div class='hero-label-bad'>No Qualifying Policy</div>"
            "<div class='hero-title'>Deadline Missed by All Policies</div>"
            "<p class='hero-reason'>" + reason + "</p>"
            "</div>",
            unsafe_allow_html=True,
        )
        chosen = min(results, key=lambda x: x["max_alarm"])

    meets_alarm = chosen["max_alarm"] <= active["deadline"]
    meets_late = chosen["late_alarms"] == 0
    alarm_color = MONITOR_COLOR if meets_alarm else ALARM_COLOR
    late_color = MONITOR_COLOR if meets_late else ALARM_COLOR
    alarm_note = "Within " + str(active["deadline"]) + " ms deadline" if meets_alarm else "Exceeds " + str(active["deadline"]) + " ms deadline"
    late_note = "All critical alarms on time" if meets_late else "Delayed past deadline"

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        metric_card("Max Alarm Response", str(chosen["max_alarm"]) + " ms", alarm_color, alarm_note)
    with c2:
        metric_card(
            "Late Alarms",
            str(chosen["late_alarms"]) + " / " + str(chosen["total_alarms"]),
            late_color,
            late_note,
        )
    with c3:
        metric_card(
            "Average Waiting Time",
            str(chosen["avg_waiting"]) + " ms",
            DASHBOARD_COLOR,
            "Across " + str(active["num_procs"]) + " processes",
        )
    with c4:
        metric_card(
            "CPU Utilization",
            str(chosen["utilization"]) + "%",
            TEXT_COLOR,
            "Seed " + str(active["seed"]) + " | gap " + str(active["mean_gap"]) + " ms",
        )

    st.markdown("#### Quick Summary")
    quick_rows = []
    for r in results:
        quick_rows.append({
            "Policy": r["policy"],
            "Status": "Meets deadline" if r["late_alarms"] == 0 else "Missed",
            "Max Alarm (ms)": r["max_alarm"],
            "Late Alarms": r["late_alarms"],
            "Avg Wait (ms)": r["avg_waiting"],
            "CPU Util (%)": r["utilization"],
        })
    quick_df = pd.DataFrame(quick_rows)
    st.dataframe(quick_df, use_container_width=True, hide_index=True)

with tab_compare:
    st.markdown("#### Policy Comparison Table")
    st.markdown(
        "<div class='legend-note'>"
        "Highlighted row = recommended policy &nbsp;|&nbsp; "
        "<span style='color:#2DD4BF; font-weight:700;'>Teal bold cell</span> = best value in each column"
        "</div>",
        unsafe_allow_html=True,
    )

    table_rows = []
    for r in results:
        table_rows.append({
            "Policy": r["policy"],
            "Avg Wait (ms)": r["avg_waiting"],
            "Turnaround (ms)": r["avg_turnaround"],
            "Avg Resp (ms)": r["avg_response"],
            "CPU Util (%)": r["utilization"],
            "Max Alarm (ms)": r["max_alarm"],
            "Late Alarms": r["late_alarms"],
        })
    compare_df = pd.DataFrame(table_rows)
    styled_df = style_comparison_table(compare_df, rec_name)
    st.dataframe(styled_df, use_container_width=True, hide_index=True)

    labels = []
    waits = []
    tats = []
    resps = []
    utils = []
    max_alarms = []
    alarm_colors = []
    for r in results:
        labels.append(r["policy"])
        waits.append(r["avg_waiting"])
        tats.append(r["avg_turnaround"])
        resps.append(r["avg_response"])
        utils.append(r["utilization"])
        max_alarms.append(r["max_alarm"])
        alarm_colors.append(MONITOR_COLOR if r["late_alarms"] == 0 else ALARM_COLOR)

    st.markdown("#### Performance Charts")
    fig_alarm = make_bar_chart(
        labels,
        max_alarms,
        "Max Alarm Response Time vs Deadline",
        "ms",
        alarm_colors,
        deadline=active["deadline"],
        width=10.4,
        height=3.2,
    )
    st.pyplot(fig_alarm)
    plt.close(fig_alarm)

    row1_l, row1_r = st.columns(2)
    with row1_l:
        fig_wt = make_bar_chart(
            labels, waits, "Average Waiting Time", "ms", DASHBOARD_COLOR
        )
        st.pyplot(fig_wt)
        plt.close(fig_wt)
    with row1_r:
        fig_tat = make_bar_chart(
            labels, tats, "Average Turnaround Time", "ms", MONITOR_COLOR
        )
        st.pyplot(fig_tat)
        plt.close(fig_tat)

    row2_l, row2_r = st.columns(2)
    with row2_l:
        fig_rt = make_bar_chart(
            labels, resps, "Average Response Time", "ms", ALARM_COLOR
        )
        st.pyplot(fig_rt)
        plt.close(fig_rt)
    with row2_r:
        fig_util = make_bar_chart(
            labels, utils, "CPU Utilization", "%", MONITOR_COLOR, suffix="%"
        )
        st.pyplot(fig_util)
        plt.close(fig_util)

with tab_timeline:
    st.markdown("#### Gantt Timeline (10-Second Window)")
    policy_names = []
    policy_lookup = {}
    for r in results:
        policy_names.append(r["policy"])
        policy_lookup[r["policy"]] = r

    default_index = 0
    if "Preemptive" in policy_names:
        default_index = policy_names.index("Preemptive")

    ctrl_l, ctrl_r = st.columns([1, 2])
    with ctrl_l:
        selected = st.selectbox("Scheduling policy", policy_names, index=default_index)

    selected_result = policy_lookup[selected]
    max_end = WINDOW_MS
    if len(selected_result["timeline"]) > 0:
        max_end = selected_result["timeline"][-1]["end"]
    max_start = max(0, ((max_end - WINDOW_MS) // 1000) * 1000)

    with ctrl_r:
        if max_start > 0:
            start_ms = st.slider(
                "Move through time (window start in ms)",
                min_value=0,
                max_value=int(max_start),
                step=1000,
                key="timeline_start",
            )
        else:
            start_ms = 0
            st.caption("Full run fits inside the first 10 seconds.")

    fig_gantt = make_timeline_chart(
        selected_result["timeline"], selected, start_ms, window_ms=WINDOW_MS
    )
    st.pyplot(fig_gantt)
    plt.close(fig_gantt)

    sel_alarm_ok = selected_result["max_alarm"] <= active["deadline"]
    sel_late_ok = selected_result["late_alarms"] == 0
    t1, t2, t3 = st.columns(3)
    with t1:
        metric_card(
            "Max Alarm Response",
            str(selected_result["max_alarm"]) + " ms",
            MONITOR_COLOR if sel_alarm_ok else ALARM_COLOR,
        )
    with t2:
        metric_card(
            "Late Alarms",
            str(selected_result["late_alarms"]) + " / " + str(selected_result["total_alarms"]),
            MONITOR_COLOR if sel_late_ok else ALARM_COLOR,
        )
    with t3:
        metric_card(
            "Average Waiting Time",
            str(selected_result["avg_waiting"]) + " ms",
            DASHBOARD_COLOR,
        )

with tab_workload:
    st.markdown("#### Generated Process Workload")
    counts = {"alarm": 0, "monitor": 0, "dashboard": 0}
    for p in procs:
        counts[p["kind"]] = counts[p["kind"]] + 1

    w1, w2, w3 = st.columns(3)
    with w1:
        metric_card("Alarm (P1, 20–100 ms)", str(counts["alarm"]), ALARM_COLOR)
    with w2:
        metric_card("Monitor (P2, 100–500 ms)", str(counts["monitor"]), MONITOR_COLOR)
    with w3:
        metric_card("Dashboard (P3, 500–2000 ms)", str(counts["dashboard"]), DASHBOARD_COLOR)

    df_workload = pd.DataFrame(procs)
    csv_bytes = df_workload.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download workload CSV",
        data=csv_bytes,
        file_name="icu_workload_seed_" + str(active["seed"]) + ".csv",
        mime="text/csv",
    )
    st.dataframe(df_workload, use_container_width=True, hide_index=True)

with tab_robust:
    st.markdown("#### Robustness Check (Seeds 1 to 10)")
    st.caption(
        "Runs each policy across 10 different workloads using the current process count, arrival gap, quanta, and deadline."
    )

    rob_rows = []
    rob_labels = []
    rob_safe = []
    rob_worst = []
    rob_colors = []

    for row in robustness:
        rob_rows.append({
            "Policy": row["policy"],
            "Zero-Late Runs (of 10)": row["zero_late_runs"],
            "Worst Alarm (ms)": row["worst_alarm"],
            "Status": "Always safe" if row["zero_late_runs"] == 10 else "Missed in some seeds",
        })
        rob_labels.append(row["policy"])
        rob_safe.append(row["zero_late_runs"])
        rob_worst.append(row["worst_alarm"])
        rob_colors.append(MONITOR_COLOR if row["zero_late_runs"] == 10 else ALARM_COLOR)

    st.dataframe(pd.DataFrame(rob_rows), use_container_width=True, hide_index=True)

    rc1, rc2 = st.columns(2)
    with rc1:
        fig_safe = make_bar_chart(
            rob_labels,
            rob_safe,
            "Zero-Late-Alarm Runs (of 10)",
            "Safe runs",
            rob_colors,
        )
        st.pyplot(fig_safe)
        plt.close(fig_safe)
    with rc2:
        fig_worst = make_bar_chart(
            rob_labels,
            rob_worst,
            "Worst Alarm Response (Seeds 1–10)",
            "ms",
            rob_colors,
            deadline=active["deadline"],
        )
        st.pyplot(fig_worst)
        plt.close(fig_worst)
