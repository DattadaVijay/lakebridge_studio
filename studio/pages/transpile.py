import streamlit as st
import requests
import io
import zipfile

def render():
    st.title("Transpile")

    if not st.session_state.analysis:
        st.warning("Please run analysis first.")
        if st.button("Back to Analyze"):
            st.session_state.page = "analyze"
            st.rerun()
        return

    st.subheader("Configuration")
    col1, col2 = st.columns(2)
    with col1:
        engine = st.selectbox(
            "Transpiler Engine",
            ["morpheus", "bladebridge", "switch"],
            format_func=lambda x: {"morpheus": "Morpheus", "bladebridge": "BladeBridge", "switch": "Switch (LLM)"}[x]
        )
    with col2:
        dialect = st.selectbox(
            "Source Dialect",
            ["mssql", "synapse", "snowflake", "redshift", "oracle", "teradata"]
        )

    if engine == "switch":
        st.info("Switch uses LLM to convert SQL to Databricks Python notebooks. Output is written to your Databricks workspace.")

    st.markdown("---")

    if st.button("Run Transpilation", type="primary"):
        with st.spinner("Transpiling with " + engine + "..."):
            try:
                resp = requests.post(
                    "http://lb_engine:8000/transpile",
                    json={"engine": engine, "source_dialect": dialect},
                    timeout=300
                )
                if resp.status_code == 200:
                    st.session_state.transpile_result = resp.json()
                    if resp.json()["status"] == "ok":
                        st.success("Transpilation complete!")
                    else:
                        st.warning("Transpilation completed with errors.")
                else:
                    st.error(resp.json().get("detail", "Unknown error"))
            except Exception as e:
                st.error(str(e))

    if st.session_state.transpile_result:
        result = st.session_state.transpile_result
        files  = result.get("files", {})

        st.markdown("---")
        st.subheader("Results — " + engine)

        if not files and "switch_runner" in result.get("stderr", "") + result.get("stdout", ""):
            st.success("Switch job triggered successfully!")
            st.info("Notebooks are being generated in your Databricks workspace at:\n\n`/Workspace/Users/dattada.vijay@gmail.com/lakebridge_output`")
            st.caption("Check your Databricks workspace to see the converted notebooks once the job completes.")
            return

        # BladeBridge / Morpheus — show file results
        st.markdown("**" + str(len(files)) + " files converted**")

        if not files:
            st.warning("No output files found.")
            if result.get("stderr"):
                st.code(result["stderr"], language="bash")
            return

        tabs = st.tabs(list(files.keys()))
        for tab, (fname, content) in zip(tabs, files.items()):
            with tab:
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown("**Original**")
                    try:
                        orig = requests.get(
                            "http://lb_engine:8000/input/" + fname, timeout=10
                        )
                        if orig.status_code == 200:
                            st.code(orig.json().get("content", ""), language="sql")
                        else:
                            st.info("Original not available")
                    except:
                        st.info("Original not available")
                with col2:
                    st.markdown("**" + engine.title() + " output**")
                    st.code(content, language="sql")

        st.markdown("---")
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, "w") as zf:
            for fname, content in files.items():
                zf.writestr(engine + "/" + fname, content)

        st.download_button(
            label="Download All Converted Files",
            data=zip_buffer.getvalue(),
            file_name="lakebridge_" + engine + "_output.zip",
            mime="application/zip",
            type="primary"
        )