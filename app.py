import streamlit as st
import pandas as pd
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go

# GCS Configuration
GCS_BUCKET = 'marketplace-350'
GCS_BASE_URL = f'https://storage.googleapis.com/{GCS_BUCKET}/images'

# Page config
st.set_page_config(
    page_title="Crew Marketplace Dashboard",
    page_icon="🛒",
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
        border-radius: 10px;
        padding: 1rem;
        text-align: center;
    }
    .listing-card {
        background-color: #ffffff;
        border: 1px solid #e0e0e0;
        border-radius: 8px;
        padding: 1rem;
        margin-bottom: 1rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .price-tag {
        background-color: #28a745;
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-weight: bold;
        display: inline-block;
    }
    .sell-badge {
        background-color: #dc3545;
        color: white;
        padding: 0.25rem 0.5rem;
        border-radius: 4px;
        font-size: 0.8rem;
    }
    .buy-badge {
        background-color: #007bff;
        color: white;
        padding: 0.25rem 0.5rem;
        border-radius: 4px;
        font-size: 0.8rem;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data(ttl=300)
def load_data():
    """Load data from CSV file"""
    df = pd.read_csv('data/marketplace.csv.gz', compression='gzip')
    
    # Convert date columns
    df['date_posted'] = pd.to_datetime(df['date_posted'])
    df['created_at'] = pd.to_datetime(df['created_at'])
    
    return df

def main():
    # Header
    st.markdown('<h1 class="main-header">🛒 Crew Marketplace Dashboard</h1>', unsafe_allow_html=True)
    
    # Load data
    df = load_data()
    
    if df.empty:
        st.warning("No data found in the database.")
        return
    
    # Sidebar filters
    st.sidebar.header("🔍 Filters")
    
    # Search
    search_term = st.sidebar.text_input("Search listings", "")
    
    # Listing type filter
    listing_types = ['All'] + sorted(df['listing_type'].dropna().unique().tolist())
    selected_type = st.sidebar.selectbox("Listing Type", listing_types)
    
    # Category filter
    categories = ['All'] + sorted(df['category'].dropna().unique().tolist())
    selected_category = st.sidebar.selectbox("Category", categories)
    
    # Price range filter
    st.sidebar.subheader("Price Range")
    price_min = st.sidebar.number_input("Min Price", value=0, min_value=0)
    price_max = st.sidebar.number_input("Max Price", value=1000000, min_value=0)
    
    # Date range filter
    st.sidebar.subheader("Date Range")
    min_date = df['date_posted'].min().date()
    max_date = df['date_posted'].max().date()
    date_range = st.sidebar.date_input(
        "Select date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )
    
    # Apply filters
    filtered_df = df.copy()
    
    if search_term:
        mask = (
            filtered_df['title'].str.contains(search_term, case=False, na=False) |
            filtered_df['description'].str.contains(search_term, case=False, na=False) |
            filtered_df['raw_text'].str.contains(search_term, case=False, na=False)
        )
        filtered_df = filtered_df[mask]
    
    if selected_type != 'All':
        filtered_df = filtered_df[filtered_df['listing_type'] == selected_type]
    
    if selected_category != 'All':
        filtered_df = filtered_df[filtered_df['category'] == selected_category]
    
    # Price filtering (handle non-numeric prices)
    def extract_price(price_str):
        if pd.isna(price_str) or price_str == '':
            return 0
        try:
            # Remove non-numeric characters except decimal point
            price_clean = ''.join(c for c in str(price_str) if c.isdigit() or c == '.')
            return float(price_clean) if price_clean else 0
        except:
            return 0
    
    filtered_df['price_numeric'] = filtered_df['price'].apply(extract_price)
    filtered_df = filtered_df[
        (filtered_df['price_numeric'] >= price_min) & 
        (filtered_df['price_numeric'] <= price_max)
    ]
    
    if len(date_range) == 2:
        filtered_df = filtered_df[
            (filtered_df['date_posted'].dt.date >= date_range[0]) &
            (filtered_df['date_posted'].dt.date <= date_range[1])
        ]
    
    # Metrics row
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("Total Listings", len(filtered_df))
    
    with col2:
        sell_count = len(filtered_df[filtered_df['listing_type'] == 'sell'])
        st.metric("For Sale", sell_count)
    
    with col3:
        buy_count = len(filtered_df[filtered_df['listing_type'] == 'buy'])
        st.metric("Wanted", buy_count)
    
    with col4:
        categories_count = filtered_df['category'].nunique()
        st.metric("Categories", categories_count)
    
    with col5:
        avg_price = filtered_df[filtered_df['price_numeric'] > 0]['price_numeric'].mean()
        st.metric("Avg Price", f"{avg_price:,.0f}" if not pd.isna(avg_price) else "N/A")
    
    # Charts row
    st.subheader("📊 Analytics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Listings by category
        category_counts = filtered_df['category'].value_counts().head(10)
        fig = px.bar(
            x=category_counts.index,
            y=category_counts.values,
            labels={'x': 'Category', 'y': 'Count'},
            title='Top 10 Categories',
            color=category_counts.values,
            color_continuous_scale='viridis'
        )
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Listings by type
        type_counts = filtered_df['listing_type'].value_counts()
        fig = px.pie(
            values=type_counts.values,
            names=type_counts.index,
            title='Listings by Type',
            color=type_counts.index,
            color_discrete_map={'sell': '#dc3545', 'buy': '#007bff'}
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Listings over time
    st.subheader("📈 Listings Over Time")
    
    time_series = filtered_df.groupby(filtered_df['date_posted'].dt.date).size().reset_index()
    time_series.columns = ['Date', 'Count']
    
    fig = px.line(
        time_series,
        x='Date',
        y='Count',
        title='Daily Listings',
        markers=True
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Listings table
    st.subheader(f"📋 Listings ({len(filtered_df)} results)")
    
    # Pagination
    page_size = 10
    total_pages = max(1, (len(filtered_df) + page_size - 1) // page_size)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        page = st.number_input("Page", min_value=1, max_value=total_pages, value=1)
    
    start_idx = (page - 1) * page_size
    end_idx = min(start_idx + page_size, len(filtered_df))
    
    page_df = filtered_df.iloc[start_idx:end_idx]
    
    for idx, row in page_df.iterrows():
        with st.container():
            # Check if listing has an image
            has_image = pd.notna(row.get('image_path')) and row.get('image_path') != ''
            
            # Convert local path to GCS URL
            image_url = None
            if has_image:
                # Convert local path like 'images/1128546292/12345.jpg' to GCS URL
                image_path = row['image_path']
                if image_path.startswith('images/'):
                    image_url = f"{GCS_BASE_URL}/{image_path[7:]}"  # Remove 'images/' prefix
                else:
                    image_url = f"{GCS_BASE_URL}/{image_path}"
            
            if has_image:
                col1, col2, col3 = st.columns([1, 2, 1])
            else:
                col1, col2 = st.columns([3, 1])
                col3 = None
            
            # Image column
            if has_image and image_url:
                with col1:
                    try:
                        st.image(image_url, use_container_width=True)
                    except Exception as e:
                        st.warning(f"Could not load image: {e}")
            
            # Content column
            with col2 if has_image else col1:
                badge_class = 'sell-badge' if row['listing_type'] == 'sell' else 'buy-badge'
                st.markdown(f"""
                <div class="listing-card">
                    <h4>{row['title'] or 'No Title'}</h4>
                    <span class="{badge_class}">{row['listing_type'].upper()}</span>
                    <span style="margin-left: 10px; color: #666;">📁 {row['category']}</span>
                    <p style="margin-top: 10px; color: #333;">{row['description'][:200] if row['description'] else 'No description'}...</p>
                    <small style="color: #888;">📅 {row['date_posted'].strftime('%Y-%m-%d %H:%M') if pd.notna(row['date_posted']) else 'Unknown'}</small>
                </div>
                """, unsafe_allow_html=True)
            
            # Price/Contact column
            with col3 if has_image else col2:
                if row['price']:
                    st.markdown(f'<span class="price-tag">{row["price"]} {row["currency"] or ""}</span>', unsafe_allow_html=True)
                
                if row['contact_info']:
                    st.markdown(f"📞 **Contact:** {row['contact_info']}")
                
                st.markdown(f"👤 **Seller:** `{row['sender_id']}`")
    
    st.info(f"Showing {start_idx + 1}-{end_idx} of {len(filtered_df)} listings")
    
    # Export option
    st.sidebar.header("📥 Export")
    if st.sidebar.button("Export to CSV"):
        csv = filtered_df.to_csv(index=False)
        st.sidebar.download_button(
            label="Download CSV",
            data=csv,
            file_name=f"marketplace_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )

if __name__ == "__main__":
    main()
