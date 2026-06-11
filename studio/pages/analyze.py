import streamlit as st
import requests
import networkx as nx
import pandas as pd

def build_graph(analysis):
    created_by  = {}
    complexity  = {}
    file_reads  = {}
    file_writes = {}

    for item in analysis["inventory"]:
        fname = item["name"]
        complexity[fname]  = item.get("complexityLevel", "UNKNOWN")
        file_reads[fname]  = []
        file_writes[fname] = []
        for rel in item.get("objectRel", []):
            obj = rel["object"]
            if rel["action"] == "create":
                created_by[obj.lower()] = fname
            elif rel["action"] == "read":
                file_reads[fname].append(obj)
            elif rel["action"] == "write":
                file_writes[fname].append(obj)

    return created_by, complexity, file_reads, file_writes


def get_node_type(name):
    if "usp_" in name:
        return "proc"
    elif "vw_" in name:
        return "view"
    return "table"


def get_label(name):
    return (name.replace(".sql","")
                .replace("dbo_usp_","")
                .replace("dbo_vw_","vw_")
                .replace("dbo_","")
                .replace("ref_",""))


def build_mermaid(analysis):
    created_by, complexity, file_reads, file_writes = build_graph(analysis)

    lines = ["graph LR"]
    edges = set()

    lines.append("    classDef table fill:#27ae60,stroke:#1e8449,color:#fff")
    lines.append("    classDef proc fill:#2980b9,stroke:#1f618d,color:#fff")
    lines.append("    classDef view fill:#8e44ad,stroke:#6c3483,color:#fff")
    lines.append("")

    for fname in complexity:
        if get_node_type(fname) not in ("proc", "view"):
            continue
        flabel = get_label(fname)

        for obj in file_reads[fname]:
            obj_key = obj.lower()
            if obj_key in created_by:
                src_label = get_label(created_by[obj_key])
                edge = f"    {src_label}([{src_label}]) --> {flabel}[{flabel}]"
                if edge not in edges:
                    edges.add(edge)
                    lines.append(edge)

        for obj in file_writes[fname]:
            obj_key = obj.lower()
            if obj_key in created_by:
                tgt_label = get_label(created_by[obj_key])
                edge = f"    {flabel}[{flabel}] --> {tgt_label}([{tgt_label}])"
                if edge not in edges:
                    edges.add(edge)
                    lines.append(edge)

    lines.append("")

    tables = [get_label(f) for f in complexity if get_node_type(f) == "table"]
    procs  = [get_label(f) for f in complexity if get_node_type(f) == "proc"]
    views  = [get_label(f) for f in complexity if get_node_type(f) == "view"]

    if tables:
        lines.append(f"    class {','.join(tables)} table")
    if procs:
        lines.append(f"    class {','.join(procs)} proc")
    if views:
        lines.append(f"    class {','.join(views)} view")

    return "\n".join(lines)


def render():
    st.title("🔍 Analyze")

    if not st.session_state.selected_objects:
        st.warning("No objects selected.")
        if st.button("← Select Objects"):
            st.session_state.page = "select"
            st.rerun()
        return

    st.markdown(f"**{len(st.session_state.selected_objects)} objects ready**")

    if st.button("▶ Run Analysis", type="primary"):
        with st.spinner("Running Lakebridge analysis..."):
            try:
                resp = requests.post(
                    "http://lb_engine:8000/analyze",
                    json={}, timeout=120
                )
                if resp.status_code == 200:
                    st.session_state.analysis = resp.json()["analysis"]
                    st.success("✅ Analysis complete!")
                else:
                    st.error(f"❌ {resp.json().get('detail', 'Unknown error')}")
            except Exception as e:
                st.error(f"❌ {e}")

    if st.session_state.analysis:
        analysis = st.session_state.analysis
        created_by, complexity, file_reads, file_writes = build_graph(analysis)

        st.markdown("---")

        st.subheader("📊 Inventory")
        rows = []
        for item in analysis["inventory"]:
            rows.append({
                "Object":     get_label(item["name"]),
                "Type":       get_node_type(item["name"]).title(),
                "Complexity": item.get("complexityLevel", ""),
                "Lines":      item.get("lineCount", 0),
                "Categories": ", ".join(item.get("scriptCategories", []))
            })
        df = pd.DataFrame(rows)

        def color_complexity(val):
            return {
                "LOW":    "background-color: #d5f5e3",
                "MEDIUM": "background-color: #fdebd0",
                "HIGH":   "background-color: #fadbd8"
            }.get(val, "")

        st.dataframe(
            df.style.map(color_complexity, subset=["Complexity"]),
            use_container_width=True
        )

        st.markdown("---")
        st.subheader("⚡ Dependency Graph")
        st.caption("🟢 Tables &nbsp;|&nbsp; 🔵 Stored Procedures &nbsp;|&nbsp; 🟣 Views")

        mermaid_code = build_mermaid(analysis)

        html = f"""
<!DOCTYPE html>
<html>
<head>
<script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
<script>mermaid.initialize({{startOnLoad:true, theme:'default', flowchart:{{curve:'basis'}}}});</script>
<style>
body {{ margin: 0; padding: 10px; background: white; }}
.mermaid {{ font-family: -apple-system, sans-serif; }}
</style>
</head>
<body>
<div class="mermaid">
{mermaid_code}
</div>
</body>
</html>
"""
        st.components.v1.html(html, height=500, scrolling=True)

        st.markdown("---")

        G = nx.DiGraph()
        for fname in complexity:
            G.add_node(fname)
            for obj in file_reads[fname]:
                obj_key = obj.lower()
                if obj_key in created_by and created_by[obj_key] != fname:
                    G.add_edge(created_by[obj_key], fname)
            for obj in file_writes[fname]:
                obj_key = obj.lower()
                if obj_key in created_by and created_by[obj_key] != fname:
                    G.add_edge(fname, created_by[obj_key])

        col1, col2 = st.columns(2)
        with col1:
            st.subheader("📋 Execution Order")
            order = list(nx.topological_sort(G))
            for i, f in enumerate(order, 1):
                ntype = get_node_type(f)
                icon  = {"table": "🟢", "proc": "🔵", "view": "🟣"}.get(ntype, "⚪")
                st.markdown(f"{i}. {icon} `{get_label(f)}`")

        with col2:
            st.subheader("🔗 Dependencies")
            for fname in complexity:
                if get_node_type(fname) not in ("proc", "view"):
                    continue
                label  = get_label(fname)
                reads  = [obj.split(".")[-1] for obj in file_reads[fname]]
                writes = [obj.split(".")[-1] for obj in file_writes[fname]]
                st.markdown(f"**{label}**")
                if reads:
                    st.caption(f"  reads: {', '.join(reads)}")
                if writes:
                    st.caption(f"  writes: {', '.join(writes)}")

        st.markdown("---")
        if st.button("Next → Transpile", type="primary"):
            st.session_state.page = "transpile"
            st.rerun()
