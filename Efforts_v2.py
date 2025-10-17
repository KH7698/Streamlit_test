import streamlit as st
import matplotlib.pyplot as plt
import pandas as pd
from io import BytesIO

st.title("Data Model")

# === Styling für alle Effort-Felder (dunkelgrau) ===
st.markdown("""
<style>
div[data-testid="stNumberInput"] input[aria-label^="Effort"] {
    background-color: #3a3a3a;
    border: 1px solid #e0b800;
    color: #ffffff;
    font-weight: 600;
    border-radius: 8px;
}
label:has(+ div input[aria-label^="Effort"]) {
    color: #7a5a00;
    font-weight: 700;
}
</style>
""", unsafe_allow_html=True)

with st.form("design_form"):
    st.write("Design (Data Dictionary)")

    # === Bereichsauswahl ===
    col1, col2, col3 = st.columns(3)
    with col1:
        mdg_m = st.checkbox("MDG-M")
        mdg_m_fields = st.number_input("Number of expected fields (MDG-M)", min_value=0, value=0, step=1)
        mdg_m_scope = st.checkbox("Implementation in Scope (MDG-M)")
    with col2:
        mdg_c = st.checkbox("MDG-C")
        mdg_c_fields = st.number_input("Number of expected fields (MDG-C)", min_value=0, value=0, step=1)
        mdg_c_scope = st.checkbox("Implementation in Scope (MDG-C)")
    with col3:
        mdg_s = st.checkbox("MDG-S")
        mdg_s_fields = st.number_input("Number of expected fields (MDG-S)", min_value=0, value=0, step=1)
        mdg_s_scope = st.checkbox("Implementation in Scope (MDG-S)")

    st.divider()

    # === Globaler Effort-Faktor ===
    factor = st.number_input(
        "Effort factor (global)",
        min_value=0.0,
        value=0.2,
        step=0.1,
        format="%.2f",
        help="Globaler Multiplikator für alle Bereiche."
    )

    st.divider()

    # === Objekt-spezifische Effort-Faktoren in einer Zeile ===
    col_f1, col_f2, col_f3 = st.columns(3)
    with col_f1:
        factor_m = st.number_input(
            "Effort OBJ Design MDG-M",
            min_value=0.0,
            value=20.0,
            step=1.0,
            format="%.2f"
        )
    with col_f2:
        factor_c = st.number_input(
            "Effort OBJ Design MDG-C",
            min_value=0.0,
            value=10.0,
            step=1.0,
            format="%.2f"
        )
    with col_f3:
        factor_s = st.number_input(
            "Effort OBJ Design MDG-S",
            min_value=0.0,
            value=10.0,
            step=1.0,
            format="%.2f"
        )

    submitted = st.form_submit_button("Übernehmen")

if submitted:
    # === Berechnungen ===
    mdg_m_effort = mdg_m_fields * (factor)
    mdg_c_effort = mdg_c_fields * (factor)
    mdg_s_effort = mdg_s_fields * (factor)

    # === Excel für Download ===
    block = pd.DataFrame({
        "Metric": [
            "Design (Data Dictionary)",
            "Number of expected fields",
            "Implementation in Scope",
            "Calculated Efforts for customer fields",
        ],
        "MDG-M": [bool(mdg_m), int(mdg_m_fields), bool(mdg_m_scope), mdg_m_effort],
        "MDG-C": [bool(mdg_c), int(mdg_c_fields), bool(mdg_c_scope), mdg_c_effort],
        "MDG-S": [bool(mdg_s), int(mdg_s_fields), bool(mdg_s_scope), mdg_s_effort],
    })

    excel_buf = BytesIO()
    with pd.ExcelWriter(excel_buf, engine="openpyxl") as writer:
        block.to_excel(writer, index=False, sheet_name="Data")
    excel_buf.seek(0)

    # === Diagramm ===
    labels = ["MDG-M", "MDG-C", "MDG-S"]
    values = [mdg_m_effort, mdg_c_effort, mdg_s_effort]
    colors = ["#4e79a7", "#59a14f", "#f28e2b"]

    fig, ax = plt.subplots()
    ax.bar(labels, values, color=colors)

    ax.set_title("Calculated Efforts for customer fields")
    ax.set_ylabel("Effort (fields × factor)")
    ax.set_xlabel("Bereich")

    ymax = max(values) if any(values) else 0
    bump = ymax * 0.05 if ymax > 0 else 0.05
    ax.set_ylim(0, ymax + bump * 8)

    for i, v in enumerate(values):
        ax.text(i, v + bump, f"{v:.2f}", ha="center", va="bottom", fontweight="bold", fontsize=10, color="#222")

    ax.grid(axis="y", linestyle="--", alpha=0.5)
    st.pyplot(fig)

    # === Download-Button ===
    st.download_button(
        "💾 Excel herunterladen",
        data=excel_buf.getvalue(),
        file_name="data_model.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

    st.success("✅ Diagramm & Excel erfolgreich erstellt.")
