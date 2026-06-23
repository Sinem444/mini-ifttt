import React from 'react';
import { Search, ChevronDown } from 'lucide-react';
import { categories } from '../data/mockData';

export default function ExploreHeader({ activeTab, setActiveTab, searchQuery, setSearchQuery, selectedCategory, setSelectedCategory }) {
  return (
    <header style={{ width: '100%', textAlign: 'center', padding: '60px 0' }}>
      <h1 style={{ fontSize: '72px', fontWeight: '900', color: '#000', margin: '0 0 20px 0' }}>Explore</h1>
      
      <div style={{ display: 'flex', justifyContent: 'center', gap: '40px', marginBottom: '40px' }}>
        {['All', 'Applets', 'Services'].map(tab => (
          <div 
            key={tab} 
            onClick={() => { setActiveTab(tab.toLowerCase()); setSearchQuery(''); }} 
            style={{ fontSize: '22px', fontWeight: '800', cursor: 'pointer', color: activeTab === tab.toLowerCase() ? '#000' : '#888', borderBottom: activeTab === tab.toLowerCase() ? '5px solid #000' : '5px solid transparent', paddingBottom: '5px' }}
          >
            {tab}
          </div>
        ))}
      </div>

      {(activeTab === 'applets' || activeTab === 'all') && (
        <div style={{ display: 'flex', justifyContent: 'center' }}>
          <div style={{ display: 'flex', alignItems: 'center', backgroundColor: '#f3f4f6', borderRadius: '40px', padding: '15px 30px', width: '90%', maxWidth: '600px' }}>
            <Search size={28} color="#888" />
            <input 
              type="text" 
              placeholder="ne yapmak istersin ?" 
              value={searchQuery} 
              onChange={(e) => setSearchQuery(e.target.value)} 
              style={{ border: 'none', backgroundColor: 'transparent', outline: 'none', width: '100%', fontSize: '22px', fontWeight: 'bold', marginLeft: '15px', color: '#000' }} 
            />
          </div>
        </div>
      )}

      {(activeTab === 'services') && (
        <div style={{ display: 'flex', justifyContent: 'center' }}>
          <div style={{ position: 'relative', width: '90%', maxWidth: '500px' }}>
            <select 
              value={selectedCategory} 
              onChange={e => setSelectedCategory(e.target.value)} 
              style={{ width: '100%', padding: '18px 25px', borderRadius: '15px', border: '3px solid #000', fontWeight: 'bold', fontSize: '18px', backgroundColor: '#fff', color: '#000', appearance: 'none', cursor: 'pointer', outline: 'none' }}
            >
              {categories.map(c => <option key={c} value={c}>{c}</option>)}
            </select>
            <div style={{ position: 'absolute', right: '20px', top: '50%', transform: 'translateY(-50%)', pointerEvents: 'none' }}>
              <ChevronDown size={24} color="#000" />
            </div>
          </div>
        </div>
      )}
    </header>
  );
}