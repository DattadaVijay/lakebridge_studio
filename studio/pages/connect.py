import streamlit as st
import pyodbc
import requests

def render():
    st.title("🔌 Connect")
    st.markdown("Connect to your SQL Server source database.")

    st.subheader("SQL Server")
    col1, col2 = st.columns(2)
    with col1:
        host = st.text_input("Host", value=st.session_state.db_host)
        user = st.text_input("Username", value=st.session_state.db_user)
    with col2:
        password = st.text_input("Password", type="password", value=st.session_state.db_password)
        database = st.text_input("Database", value=st.session_state.db_name)

    if st.button("Test Connection", type="primary"):
        try:
            conn_str = (
                f"DRIVER={{ODBC Driver 18 for SQL Server}};"
                f"SERVER={host},1433;DATABASE={database};"
                f"UID={user};PWD={password};TrustServerCertificate=yes;"
            )
            conn = pyodbc.connect(conn_str, timeout=5)
            conn.close()
            st.session_state.db_connected = True
            st.session_state.db_host     = host
            st.session_state.db_user     = user
            st.session_state.db_password = password
            st.session_state.db_name     = database
            st.success("✅ Connected to SQL Server!")
        except Exception as e:
            st.session_state.db_connected = False
            st.error(f"❌ {e}")

    if st.session_state.db_connected:
        st.markdown("---")
        if st.button("Next → Select Objects", type="primary"):
            st.session_state.page = "select"
            st.rerun()
