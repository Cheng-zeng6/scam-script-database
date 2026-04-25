"""
Scam Script Database Dashboard
A Streamlit dashboard for exploring and searching scam script tactics
"""

import streamlit as st
import sqlite3
import pandas as pd
import os
import plotly.express as px
import plotly.graph_objects as go

# Page config
st.set_page_config(
    page_title="Scam Script Database",
    page_icon="🔍",
    layout="wide"
)

# Database path
DB_PATH = os.path.join(os.path.dirname(__file__), "scam_script_database.db")

# Color palette
COLORS = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', 
          '#DDA0DD', '#98D8C8', '#F7DC6F', '#BB8FCE', '#85C1E9']

def get_connection():
    """Get database connection"""
    return sqlite3.connect(DB_PATH)

def load_tactic_summary():
    """Load tactic summary data"""
    conn = get_connection()
    df = pd.read_sql("SELECT * FROM tactic_summary ORDER BY count DESC", conn)
    conn.close()
    return df

def load_scripts(tactic=None, scam_type=None, search_text=None, limit=100):
    """Load scripts with filters"""
    conn = get_connection()

    query = "SELECT * FROM scripts WHERE 1=1"
    params = []

    if tactic and tactic != "All":
        query += " AND final_tactic_tags LIKE ?"
        params.append(f"%{tactic}%")

    if scam_type and scam_type != "All":
        query += " AND final_scam_type = ?"
        params.append(scam_type)

    if search_text:
        query += " AND segment_text LIKE ?"
        params.append(f"%{search_text}%")

    query += " ORDER BY segment_len DESC LIMIT ?"
    params.append(limit)

    df = pd.read_sql(query, conn, params=params)
    conn.close()
    return df

def load_codebook(layer=None):
    """Load codebook entries"""
    conn = get_connection()

    if layer and layer != "All":
        df = pd.read_sql("SELECT * FROM codebook WHERE layer = ?", conn, params=[layer])
    else:
        df = pd.read_sql("SELECT * FROM codebook", conn)

    conn.close()
    return df

def load_distribution_data():
    """Load distribution data for charts"""
    conn = get_connection()

    # Tactic distribution
    tactic_df = pd.read_sql("""
        SELECT final_tactic_tags as tactic, COUNT(*) as count
        FROM scripts
        WHERE final_tactic_tags != ''
        GROUP BY final_tactic_tags
        ORDER BY count DESC
        LIMIT 20
    """, conn)

    # Scam type distribution
    scam_df = pd.read_sql("""
        SELECT final_scam_type as scam_type, COUNT(*) as count
        FROM scripts
        WHERE final_scam_type != ''
        GROUP BY final_scam_type
        ORDER BY count DESC
    """, conn)

    # Script stage distribution
    stage_df = pd.read_sql("""
        SELECT final_script_stage as stage, COUNT(*) as count
        FROM scripts
        WHERE final_script_stage != ''
        GROUP BY final_script_stage
        ORDER BY count DESC
    """, conn)

    conn.close()
    return tactic_df, scam_df, stage_df

def create_pie_chart(df, value_col, name_col, title, color=None):
    """Create a donut pie chart with external labels"""
    fig = px.pie(
        df, 
        values=value_col, 
        names=name_col, 
        title=title,
        hole=0.5,
        color_discrete_sequence=color or COLORS
    )
    fig.update_traces(
        textposition='outside',
        textinfo='percent',
        hovertemplate='%{label}<br>%{percent}<extra></extra>'
    )
    fig.update_layout(
        font_size=12,
        showlegend=True,
        legend=dict(orientation="v", yanchor="middle", y=0.5, xanchor="left", x=1.02),
        margin=dict(t=60, b=20, l=20, r=150),
        height=450
    )
    return fig

def main():
    # ====== Header & Introduction ======
    st.title("🔍 Scam Script Database")
    st.markdown("**A Multi-Layer Annotated Repository of Fraud Communication Tactics**")
    
    # Project Overview
    with st.container(border=True):
        st.markdown("### Project Overview")
        
        col_intro1, col_intro2 = st.columns([1, 1])
        
        with col_intro1:
            st.markdown("""
            **Data Source**
            - **Collection**: 216,878 annotated text segments
            - **Origin**: Online fraud discussion forums and scam exposure platforms
            - **Language**: Primarily Chinese (Traditional/Simplified)
            - **Period**: Real-time collection from public platforms
            
            **What We Analyzed**
            - Psychological persuasion tactics used by scammers
            - Scam type classification (investment, romance, phishing, etc.)
            - Script stage identification (grooming, extraction, exit strategies)
            """)
        
        with col_intro2:
            st.markdown("""
            **Annotation Schema (5 Layers)**
            - **Layer 1**: Text Role (grooming vs. extraction)
            - **Layer 2**: Scam Type (investment, romance, task, etc.)
            - **Layer 3**: Script Stage (pre-contact, contact, development, etc.)
            - **Layer 4**: Tactic Tags (urgency, authority, reciprocity, etc.)
            - **Layer 5**: Operation Tags (payment methods, account types)
            
            **Research Value**
            - Understand fraud communication patterns
            - Improve scam detection systems
            - Support anti-fraud education materials
            """)
    
    # Tabs
    tab1, tab2, tab3 = st.tabs(["📊 Overview", "🔎 Search", "📖 Codebook"])

    with tab1:
        st.header("Distribution Overview")

        # Load distribution data
        tactic_df, scam_df, stage_df = load_distribution_data()

        # Metrics
        col1, col2, col3 = st.columns(3)
        total_scripts = tactic_df['count'].sum()
        with col1:
            st.metric("Total Scripts", f"{total_scripts:,}")
        with col2:
            st.metric("Unique Tactics", len(tactic_df))
        with col3:
            st.metric("Scam Types", len(scam_df))

        # ====== Chart 1: Tactic Distribution (独占一行) ======
        st.markdown("### Tactic Distribution")
        if not tactic_df.empty:
            fig = create_pie_chart(
                tactic_df.head(10), 
                'count', 'tactic',
                'Top 10 Persuasion Tactics',
                color=COLORS[:min(len(tactic_df), 10)]
            )
            st.plotly_chart(fig, width='stretch')
            
            with st.expander("📋 View Data Table"):
                st.dataframe(tactic_df.head(10), width='stretch')

        st.markdown("---")

        # ====== Chart 2: Scam Type Distribution (独占一行) ======
        st.markdown("### Scam Type Distribution")
        if not scam_df.empty:
            fig = create_pie_chart(
                scam_df.head(8), 
                'count', 'scam_type',
                'Scam Type Distribution',
                color=COLORS[:min(len(scam_df), 8)]
            )
            st.plotly_chart(fig, width='stretch')
            
            with st.expander("📋 View Data Table"):
                st.dataframe(scam_df, width='stretch')

        st.markdown("---")

        # ====== Chart 3: Script Stage Distribution (独占一行) ======
        st.markdown("### Script Stage Distribution")
        if not stage_df.empty:
            fig = create_pie_chart(
                stage_df.head(8), 
                'count', 'stage',
                'Script Stage Distribution',
                color=COLORS[:min(len(stage_df), 8)]
            )
            st.plotly_chart(fig, width='stretch')
            
            with st.expander("📋 View Data Table"):
                st.dataframe(stage_df, width='stretch')

    with tab2:
        st.header("Search Scripts")
        
        # Filters
        st.subheader("Filters")
        col1, col2 = st.columns(2)
        
        with col1:
            tactic_summary = load_tactic_summary()
            tactic_options = ["All"] + list(tactic_summary['tactic'].dropna().unique())
            selected_tactic = st.selectbox("Tactic", tactic_options)
        
        with col2:
            scam_type_options = ["All", "investment", "relationship_trust", "credential_phishing",
                                 "loan_account", "transaction_refund", "task_job", "extortion", "prize_benefit"]
            selected_scam_type = st.selectbox("Scam Type", scam_type_options)
        
        search_text = st.text_input("Search Text", "")
        num_results = st.slider("Number of results", 10, 200, 50)

        # Search button
        if st.button("Search"):
            df = load_scripts(
                tactic=selected_tactic,
                scam_type=selected_scam_type,
                search_text=search_text if search_text else None,
                limit=num_results
            )

            if not df.empty:
                st.success(f"Found {len(df)} scripts")

                for idx, row in df.iterrows():
                    with st.expander(f"[{row['final_scam_type']}] {row['final_tactic_tags'][:50]}..."):
                        st.text_area(
                            "Script",
                            row['segment_text'],
                            height=100,
                            key=f"script_{idx}",
                            disabled=True
                        )

                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.write(f"**Type:** {row['final_scam_type']}")
                        with col2:
                            st.write(f"**Stage:** {row['final_script_stage']}")
                        with col3:
                            st.write(f"**Tactic:** {row['final_tactic_tags']}")
            else:
                st.info("No scripts found")

    with tab3:
        st.header("Codebook")

        codebook_df = load_codebook()

        if not codebook_df.empty:
            layers = codebook_df['layer'].unique()
            selected_layer = st.selectbox("Select Layer", ["All"] + list(layers))

            if selected_layer != "All":
                filtered_df = codebook_df[codebook_df['layer'] == selected_layer]
            else:
                filtered_df = codebook_df

            for idx, row in filtered_df.iterrows():
                with st.expander(f"{row['layer']}: {row['label']}"):
                    st.markdown(f"**Definition:** {row['definition']}")
                    st.markdown(f"**Include if:** {row['include_if']}")
                    st.markdown(f"**Exclude if:** {row['exclude_if']}")

    # Footer
    st.markdown("---")
    st.markdown("Built with Streamlit | Data source: fraud_strategy_final_coded_segments.csv")

if __name__ == "__main__":
    main()
