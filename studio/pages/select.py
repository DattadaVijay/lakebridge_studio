import streamlit as st
import pyodbc
import requests


def get_connection():
    conn_str = (
        "DRIVER={ODBC Driver 18 for SQL Server};"
        "SERVER=" + st.session_state.db_host + ",1433;"
        "DATABASE=" + st.session_state.db_name + ";"
        "UID=" + st.session_state.db_user + ";"
        "PWD=" + st.session_state.db_password + ";"
        "TrustServerCertificate=yes;"
    )
    return pyodbc.connect(conn_str)


def get_objects(conn, obj_type):
    cursor = conn.cursor()
    if obj_type == "Tables":
        cursor.execute("""
            SELECT TABLE_SCHEMA, TABLE_NAME
            FROM INFORMATION_SCHEMA.TABLES
            WHERE TABLE_TYPE = 'BASE TABLE'
            ORDER BY TABLE_SCHEMA, TABLE_NAME
        """)
    elif obj_type == "Views":
        cursor.execute("""
            SELECT TABLE_SCHEMA, TABLE_NAME
            FROM INFORMATION_SCHEMA.VIEWS
            WHERE TABLE_SCHEMA NOT IN ('sys', 'INFORMATION_SCHEMA')
            ORDER BY TABLE_SCHEMA, TABLE_NAME
        """)
    elif obj_type == "Stored Procedures":
        cursor.execute("""
            SELECT ROUTINE_SCHEMA, ROUTINE_NAME
            FROM INFORMATION_SCHEMA.ROUTINES
            WHERE ROUTINE_TYPE = 'PROCEDURE'
            AND ROUTINE_SCHEMA NOT IN ('sys')
            ORDER BY ROUTINE_SCHEMA, ROUTINE_NAME
        """)
    return cursor.fetchall()


def get_object_definition(conn, schema, name, obj_type):
    cursor = conn.cursor()
    if obj_type == "Tables":
        cursor.execute("""
            SELECT
                'CREATE TABLE ' + TABLE_SCHEMA + '.' + TABLE_NAME + ' (' + CHAR(10) +
                STRING_AGG(
                    '    ' + COLUMN_NAME + ' ' + DATA_TYPE +
                    CASE WHEN CHARACTER_MAXIMUM_LENGTH IS NOT NULL
                         THEN '(' + CAST(CHARACTER_MAXIMUM_LENGTH AS VARCHAR) + ')'
                         ELSE '' END +
                    CASE WHEN IS_NULLABLE = 'NO' THEN ' NOT NULL' ELSE ' NULL' END,
                    ',' + CHAR(10)
                ) WITHIN GROUP (ORDER BY ORDINAL_POSITION) +
                CHAR(10) + ');'
            FROM INFORMATION_SCHEMA.COLUMNS
            WHERE TABLE_SCHEMA = ? AND TABLE_NAME = ?
            GROUP BY TABLE_SCHEMA, TABLE_NAME
        """, schema, name)
    else:
        cursor.execute("SELECT OBJECT_DEFINITION(OBJECT_ID(?))", schema + "." + name)
    row = cursor.fetchone()
    return row[0] if row else ""


def render():
    st.title("Select Objects")

    if not st.session_state.db_connected:
        st.warning("Please connect to SQL Server first.")
        if st.button("Go to Connect"):
            st.session_state.page = "connect"
            st.rerun()
        return

    try:
        conn = get_connection()
    except Exception as e:
        st.error("Connection error: " + str(e))
        return

    # Show what's already in input
    try:
        existing = requests.get("http://lb_engine:8000/input/files", timeout=5).json().get("files", [])
        if existing:
            st.info("Already in input: " + ", ".join(existing))
            if st.button("Clear All", type="secondary"):
                requests.delete("http://lb_engine:8000/input/clear")
                st.session_state.selected_objects = []
                st.session_state.analysis = None
                st.rerun()
    except:
        pass

    obj_type = st.selectbox("Object Type", ["Tables", "Views", "Stored Procedures"])
    objects  = get_objects(conn, obj_type)

    if not objects:
        st.info("No " + obj_type + " found in " + st.session_state.db_name)
        conn.close()
        return

    st.markdown("**" + str(len(objects)) + " " + obj_type + " found**")

    # Select All / Deselect All buttons
    col_a, col_b, _ = st.columns([1, 1, 4])
    with col_a:
        if st.button("Select All", key="btn_select_all_" + obj_type):
            for row in objects:
                schema, name = row[0], row[1]
                st.session_state["obj_" + obj_type + "_" + schema + "." + name] = True
            st.rerun()
    with col_b:
        if st.button("Deselect All", key="btn_deselect_all_" + obj_type):
            for row in objects:
                schema, name = row[0], row[1]
                st.session_state["obj_" + obj_type + "_" + schema + "." + name] = False
            st.rerun()

    selected = []
    for row in objects:
        schema, name = row[0], row[1]
        label   = schema + "." + name
        key     = "obj_" + obj_type + "_" + label
        checked = st.checkbox(label, key=key)
        if checked:
            selected.append({"schema": schema, "name": name, "type": obj_type})

    st.markdown("**" + str(len(selected)) + " selected**")

    if selected and st.button("Add to Lakebridge", type="primary"):
        with st.spinner("Extracting SQL definitions..."):
            errors = []
            for obj in selected:
                definition = get_object_definition(conn, obj["schema"], obj["name"], obj["type"])
                if definition:
                    filename = obj["schema"] + "_" + obj["name"] + ".sql"
                    resp = requests.post(
                        "http://lb_engine:8000/upload-content",
                        json={"filename": filename, "content": definition}
                    )
                    if resp.status_code != 200:
                        errors.append(obj["name"])

            st.session_state.selected_objects += [
                o for o in selected
                if o not in st.session_state.selected_objects
            ]
            st.session_state.analysis = None

            if errors:
                st.warning("Could not extract: " + str(errors))
            else:
                st.success(str(len(selected)) + " objects added!")
            st.rerun()

    if st.session_state.selected_objects:
        st.markdown("---")
        if st.button("Next - Analyze", type="primary"):
            st.session_state.page = "analyze"
            st.rerun()

    conn.close()