import React, { useState, useEffect } from 'react';
import './App.css';

const API_URL = 'http://localhost:8000';

function App() {
  const [listings, setListings] = useState([]);
  const [categories, setCategories] = useState([]);
  const [stats, setStats] = useState(null);
  const [filters, setFilters] = useState({
    category: '',
    listing_type: '',
    search: ''
  });

  useEffect(() => {
    fetchListings();
    fetchCategories();
    fetchStats();
  }, [filters]);

  const fetchListings = async () => {
    try {
      const params = new URLSearchParams(filters);
      const res = await fetch(`${API_URL}/listings?${params}`);
      const data = await res.json();
      setListings(data);
    } catch (error) {
      console.error('Error fetching listings:', error);
    }
  };

  const fetchCategories = async () => {
    try {
      const res = await fetch(`${API_URL}/categories`);
      const data = await res.json();
      setCategories(data.categories);
    } catch (error) {
      console.error('Error fetching categories:', error);
    }
  };

  const fetchStats = async () => {
    try {
      const res = await fetch(`${API_URL}/stats`);
      const data = await res.json();
      setStats(data);
    } catch (error) {
      console.error('Error fetching stats:', error);
    }
  };

  return (
    <div className="App">
      <header className="app-header">
        <h1>🇪🇹 CrewMarketplace</h1>
        <p>Buy & Sell from Ethiopian Airlines Crew Community</p>
      </header>

      {stats && (
        <div className="stats-bar">
          <div className="stat-item">
            <span className="stat-number">{stats.total_listings}</span>
            <span className="stat-label">Listings</span>
          </div>
          <div className="stat-item">
            <span className="stat-number">{stats.by_type?.sell || 0}</span>
            <span className="stat-label">For Sale</span>
          </div>
          <div className="stat-item">
            <span className="stat-number">{stats.by_type?.buy || 0}</span>
            <span className="stat-label">Wanted</span>
          </div>
        </div>
      )}

      <div className="filters">
        <input 
          type="text" 
          placeholder="Search listings..."
          value={filters.search}
          onChange={(e) => setFilters({...filters, search: e.target.value})}
          className="search-input"
        />
        
        <select 
          value={filters.category}
          onChange={(e) => setFilters({...filters, category: e.target.value})}
          className="filter-select"
        >
          <option value="">All Categories</option>
          {categories.map(cat => (
            <option key={cat} value={cat}>{cat}</option>
          ))}
        </select>

        <select
          value={filters.listing_type}
          onChange={(e) => setFilters({...filters, listing_type: e.target.value})}
          className="filter-select"
        >
          <option value="">All Types</option>
          <option value="sell">For Sale</option>
          <option value="buy">Wanted</option>
        </select>
      </div>

      <div className="listings-grid">
        {listings.length === 0 ? (
          <div className="no-results">
            <p>No listings found. Start by scraping some Telegram groups!</p>
          </div>
        ) : (
          listings.map(listing => (
            <div key={listing.id} className={`listing-card ${listing.listing_type}`}>
              <div className="card-header">
                <span className={`badge ${listing.listing_type}`}>
                  {listing.listing_type === 'sell' ? 'For Sale' : 'Wanted'}
                </span>
                <span className="category">{listing.category}</span>
              </div>
              <h3>{listing.title}</h3>
              <p className="description">{listing.description}</p>
              {listing.price && (
                <div className="price">
                  💰 {listing.price} {listing.currency}
                </div>
              )}
              <div className="meta">
                <span>📱 {listing.group_name}</span>
                <span>📅 {new Date(listing.date_posted).toLocaleDateString()}</span>
              </div>
              {listing.contact_info && (
                <div className="contact">📞 {listing.contact_info}</div>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  );
}

export default App;
