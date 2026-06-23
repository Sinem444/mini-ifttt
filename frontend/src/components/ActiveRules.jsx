import React from 'react';
import { X } from 'lucide-react';

export default function ActiveRules({ myRules, deleteRule, getRuleDisplayData }) {
  if (myRules.length === 0) return null;

  return (
    <div style={{ marginTop: '40px', marginBottom: '80px', borderTop: '2px solid #eee', paddingTop: '40px' }}>
      <h2 style={{ fontWeight: '900', fontSize: '32px', marginBottom: '30px', color: '#000' }}>
        📋 Aktif Kurallarım ({myRules.length})
      </h2>
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(320px, 1fr))', gap: '30px' }}>
        {myRules.map((rule) => {
          const display = getRuleDisplayData(rule); 
          return (
            <div key={rule.id} style={{ backgroundColor: '#fff', padding: '25px', borderRadius: '20px', border: '2px solid #bfdbfe', position: 'relative', boxShadow: '0 4px 15px rgba(0,0,0,0.05)' }}>
              <button 
                onClick={() => deleteRule(rule.id)} 
                style={{ position: 'absolute', top: '20px', right: '20px', backgroundColor: 'transparent', border: 'none', cursor: 'pointer', color: '#ff4b2b', transition: '0.2s' }}
              >
                <X size={22} />
              </button>
              <div style={{ display: 'flex', alignItems: 'center', gap: '15px', marginBottom: '15px' }}>
                <div style={{ fontSize: '24px', backgroundColor: '#eff6ff', padding: '12px', borderRadius: '15px' }}>{display.icon}</div>
                <span style={{ fontWeight: '900', fontSize: '18px', color: '#1e3a8a' }}>{display.title}</span>
              </div>
              <div style={{ fontSize: '15px', color: '#64748b', lineHeight: '1.6', fontWeight: '500' }}>{display.desc}</div>
            </div>
          );
        })}
      </div>
    </div>
  );
}