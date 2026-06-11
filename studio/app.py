import streamlit as st

st.set_page_config(
    page_title="Lakebridge Studio",
    page_icon="🌉",
    layout="wide"
)

defaults = {
    "page":              "connect",
    "db_connected":      False,
    "selected_objects":  [],
    "analysis":          None,
    "transpile_result":  None,
    "db_host":           "lb_sqlserver",
    "db_user":           "sa",
    "db_password":       "RetailDB@2024!",
    "db_name":           "RetailDB",
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

with st.sidebar:
    st.title("🌉 Lakebridge Studio")
    st.markdown("---")

    pages = {
        "connect":   "1️⃣  Connect",
        "select":    "2️⃣  Select Objects",
        "analyze":   "3️⃣  Analyze",
        "transpile": "4️⃣  Transpile",
    }

    for key, label in pages.items():
        if st.button(label, use_container_width=True,
                     type="primary" if st.session_state.page == key else "secondary"):
            st.session_state.page = key
            st.rerun()

    st.markdown("---")
    st.markdown("**Status**")
    st.markdown("🟢 SQL Server" if st.session_state.db_connected else "🔴 SQL Server")
    st.markdown(f"📦 {len(st.session_state.selected_objects)} objects selected")
    if st.session_state.analysis:
        st.markdown("✅ Analysis done")
    if st.session_state.transpile_result:
        st.markdown("✅ Transpile done")

page = st.session_state.page

if page == "connect":
    import pages.connect as p
    p.render()
elif page == "select":
    import pages.select as p
    p.render()
elif page == "analyze":
    import pages.analyze as p
    p.render()
elif page == "transpile":
    import pages.transpile as p
    p.render()
