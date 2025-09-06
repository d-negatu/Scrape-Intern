import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import logging

from application_tracker import ApplicationTracker
from config import APPLICATION_STATUSES

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="Job Application Tracker",
    page_icon="📋",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .status-applied { color: #28a745; font-weight: bold; }
    .status-interview { color: #ffc107; font-weight: bold; }
    .status-accepted { color: #28a745; font-weight: bold; }
    .status-rejected { color: #dc3545; font-weight: bold; }
    .status-not-applied { color: #6c757d; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def initialize_tracker():
    """Initialize the application tracker with caching"""
    tracker = ApplicationTracker()
    if tracker.initialize():
        return tracker
    return None

def format_status(status):
    """Format status with appropriate styling"""
    status_classes = {
        'Applied': 'status-applied',
        'Interview Scheduled': 'status-interview',
        'Interview Completed': 'status-interview',
        'Accepted': 'status-accepted',
        'Rejected': 'status-rejected',
        'Not Applied': 'status-not-applied'
    }
    
    css_class = status_classes.get(status, 'status-not-applied')
    return f'<span class="{css_class}">{status}</span>'

def main():
    # Header
    st.markdown('<h1 class="main-header">📋 Job Application Tracker</h1>', unsafe_allow_html=True)
    
    # Initialize tracker
    tracker = initialize_tracker()
    
    if not tracker:
        st.error("❌ Failed to initialize the application tracker. Please check your Google Sheets configuration.")
        st.stop()
    
    # Sidebar
    st.sidebar.title("🔧 Actions")
    
    # Sync button
    if st.sidebar.button("🔄 Sync from GitHub", help="Fetch latest internship opportunities"):
        with st.spinner("Syncing internships from GitHub..."):
            new_count = tracker.sync_internships_from_github()
            if new_count > 0:
                st.sidebar.success(f"✅ Added {new_count} new opportunities!")
            else:
                st.sidebar.info("ℹ️ No new opportunities found")
            st.rerun()
    
    # Export button
    if st.sidebar.button("📊 Export to CSV"):
        csv_file = tracker.export_to_csv()
        if csv_file:
            st.sidebar.success(f"✅ Exported to {csv_file}")
    
    # Statistics
    stats = tracker.get_statistics()
    
    # Main metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Opportunities", stats['total_applications'])
    
    with col2:
        st.metric("Applied", stats['applied_count'])
    
    with col3:
        st.metric("Interviews", stats['interview_count'])
    
    with col4:
        st.metric("Accepted", stats['accepted_count'])
    
    # Tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📋 All Applications", "🔍 Search & Filter", "📈 Statistics", "⚙️ Manage Applications"])
    
    with tab1:
        st.header("All Applications")
        
        # Status filter
        status_filter = st.selectbox("Filter by Status", ["All"] + APPLICATION_STATUSES)
        
        # Get applications
        if status_filter == "All":
            applications = tracker.applications
        else:
            applications = tracker.get_applications_by_status(status_filter)
        
        if applications:
            # Convert to DataFrame for display
            df = pd.DataFrame(applications)
            
            # Remove row_index from display
            display_df = df.drop('row_index', axis=1)
            
            # Format the DataFrame
            display_df['Status'] = display_df['Status'].apply(lambda x: format_status(x))
            
            # Display table
            st.dataframe(
                display_df,
                use_container_width=True,
                height=400
            )
            
            # Application details
            st.subheader("📝 Application Details")
            
            if len(applications) > 0:
                selected_idx = st.selectbox(
                    "Select an application to view details:",
                    range(len(applications)),
                    format_func=lambda x: f"{applications[x]['company']} - {applications[x]['role']}"
                )
                
                if selected_idx is not None:
                    app = applications[selected_idx]
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write(f"**Company:** {app['company']}")
                        st.write(f"**Role:** {app['role']}")
                        st.write(f"**Location:** {app['location']}")
                        st.write(f"**Status:** {format_status(app['status'])}")
                    
                    with col2:
                        st.write(f"**Date Applied:** {app['date_applied'] or 'Not applied yet'}")
                        st.write(f"**Last Updated:** {app['last_updated']}")
                        st.write(f"**Notes:** {app['notes'] or 'No notes'}")
                    
                    # Action buttons
                    st.subheader("🎯 Actions")
                    
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        if st.button("✅ Mark as Applied", key=f"apply_{selected_idx}"):
                            notes = st.text_input("Add notes (optional):", key=f"notes_{selected_idx}")
                            if tracker.apply_to_job(app['row_index'], notes):
                                st.success("✅ Application status updated!")
                                st.rerun()
                    
                    with col2:
                        new_status = st.selectbox("Update Status:", APPLICATION_STATUSES, key=f"status_{selected_idx}")
                        if st.button("🔄 Update Status", key=f"update_{selected_idx}"):
                            notes = st.text_input("Add notes (optional):", key=f"update_notes_{selected_idx}")
                            if tracker.update_application_status(app['row_index'], new_status, notes):
                                st.success("✅ Status updated!")
                                st.rerun()
                    
                    with col3:
                        if app['application_url']:
                            st.link_button("🌐 Apply Now", app['application_url'])
                        if app['simplify_url']:
                            st.link_button("📝 Simplify", app['simplify_url'])
        else:
            st.info("No applications found. Click 'Sync from GitHub' to get started!")
    
    with tab2:
        st.header("Search & Filter Applications")
        
        # Search
        search_query = st.text_input("🔍 Search by company, role, or location:")
        
        if search_query:
            results = tracker.search_applications(search_query)
            if results:
                st.write(f"Found {len(results)} applications:")
                
                for app in results:
                    with st.expander(f"{app['company']} - {app['role']}"):
                        st.write(f"**Location:** {app['location']}")
                        st.write(f"**Status:** {format_status(app['status'])}")
                        st.write(f"**Date Applied:** {app['date_applied'] or 'Not applied yet'}")
                        if app['notes']:
                            st.write(f"**Notes:** {app['notes']}")
            else:
                st.info("No applications found matching your search.")
        
        # Company filter
        companies = list(set([app['company'] for app in tracker.applications]))
        companies.sort()
        
        selected_company = st.selectbox("Filter by Company:", ["All"] + companies)
        
        if selected_company != "All":
            company_apps = tracker.get_applications_by_company(selected_company)
            if company_apps:
                st.write(f"Applications for {selected_company}:")
                
                df = pd.DataFrame(company_apps)
                display_df = df.drop('row_index', axis=1)
                display_df['Status'] = display_df['Status'].apply(lambda x: format_status(x))
                
                st.dataframe(display_df, use_container_width=True)
    
    with tab3:
        st.header("📈 Application Statistics")
        
        # Status breakdown
        st.subheader("Status Breakdown")
        status_data = stats['by_status']
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.bar_chart(status_data)
        
        with col2:
            for status, count in status_data.items():
                if count > 0:
                    st.write(f"**{status}:** {count}")
        
        # Company breakdown
        st.subheader("Top Companies")
        company_data = stats['by_company']
        
        if company_data:
            # Show top 10 companies
            top_companies = dict(list(company_data.items())[:10])
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.bar_chart(top_companies)
            
            with col2:
                for company, count in top_companies.items():
                    st.write(f"**{company}:** {count}")
        
        # Recent applications
        st.subheader("Recent Applications (Last 7 Days)")
        recent_apps = tracker.get_recent_applications(7)
        
        if recent_apps:
            st.write(f"Applied to {len(recent_apps)} jobs in the last 7 days:")
            for app in recent_apps:
                st.write(f"• {app['company']} - {app['role']} ({app['date_applied']})")
        else:
            st.info("No applications in the last 7 days")
    
    with tab4:
        st.header("⚙️ Manage Applications")
        
        # Bulk actions
        st.subheader("Bulk Actions")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🔄 Refresh Data"):
                tracker.applications = tracker.sheets_manager.get_all_applications()
                st.success("✅ Data refreshed!")
                st.rerun()
        
        with col2:
            if st.button("📊 Export All Data"):
                csv_file = tracker.export_to_csv()
                if csv_file:
                    st.success(f"✅ Exported to {csv_file}")
        
        # Spreadsheet info
        st.subheader("📊 Spreadsheet Information")
        
        spreadsheet_url = tracker.sheets_manager.get_spreadsheet_url()
        if spreadsheet_url:
            st.write(f"**Spreadsheet URL:** [Open in Google Sheets]({spreadsheet_url})")
        
        # Configuration
        st.subheader("⚙️ Configuration")
        
        st.info("""
        **Current Configuration:**
        - Google Sheets integration: ✅ Active
        - GitHub repository: Summer 2026 Internships
        - Auto-sync: Manual (click sync button)
        """)
        
        # Help
        st.subheader("❓ Help")
        
        with st.expander("How to use this tracker"):
            st.markdown("""
            **Getting Started:**
            1. Click "Sync from GitHub" to fetch internship opportunities
            2. Browse applications in the "All Applications" tab
            3. Click on an application to view details and update status
            4. Use "Search & Filter" to find specific applications
            5. Check "Statistics" to track your progress
            
            **Updating Applications:**
            - Use "Mark as Applied" to quickly mark applications
            - Use "Update Status" to change to any status
            - Add notes to track additional information
            
            **Tips:**
            - Sync regularly to get new opportunities
            - Export data periodically as backup
            - Use the search function to find specific companies or roles
            """)

if __name__ == "__main__":
    main()
