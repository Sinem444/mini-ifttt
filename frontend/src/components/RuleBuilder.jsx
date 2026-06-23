import React from 'react';
import { ChevronDown } from 'lucide-react';
import { triggerOptions } from '../data/mockData';

export default function RuleBuilder({ setRuleName, triggerType, setTriggerType, setOperator, setThreshold, actionType, setActionType, addRuleToBackend }) {
  return (
    <div style={{ backgroundColor: '#f9fafb', padding: '40px', borderRadius: '35px', border: '4px dashed #00a0ff', marginBottom: '60px', boxShadow: '0 10px 30px rgba(0,0,0,0.02)' }}>
      <h2 style={{ fontWeight: '900', fontSize: '32px', marginBottom: '30px', color: '#000' }}>🛠️ Yeni Otomasyon Oluştur (Gelişmiş)</h2>
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '20px', alignItems: 'end' }}>
        
        <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
          <label style={{ fontWeight: '900', fontSize: '13px', color: '#555' }}>KURAL ADI</label>
          <input type="text" onChange={(e) => setRuleName(e.target.value)} style={{ padding: '15px', borderRadius: '15px', border: '2px solid #eee', outline: 'none' }} />
        </div>
        
        <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
          <label style={{ fontWeight: '900', fontSize: '13px', color: '#555' }}>NE KONTROL EDİLSİN?</label>
          <select value={triggerType} onChange={(e) => setTriggerType(e.target.value)} style={{ padding: '15px', borderRadius: '15px', border: '2px solid #eee', height: '52px', fontWeight: '700' }}>
            <option value="" disabled>Seçiniz...</option>
            {triggerOptions.map((opt) => <option key={opt.value} value={opt.value}>{opt.label}</option>)}
          </select>
        </div>
        
        <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
          <label style={{ fontWeight: '900', fontSize: '13px', color: '#555' }}>MANTIK</label>
          <select onChange={(e) => setOperator(e.target.value)} style={{ padding: '15px', borderRadius: '15px', border: '2px solid #eee', height: '52px' }}>
            <option value="gt">Büyükse (&gt;)</option>
            <option value="lt">Küçükse (&lt;)</option>
            <option value="eq">Eşitse (=)</option>
          </select>
        </div>
        
        <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
          <label style={{ fontWeight: '900', fontSize: '13px', color: '#555' }}>EŞİK DEĞER</label>
          <input type="number" onChange={(e) => setThreshold(e.target.value)} style={{ padding: '15px', borderRadius: '15px', border: '2px solid #eee' }} />
        </div>
        
        <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
          <label style={{ fontWeight: '900', fontSize: '13px', color: '#555' }}>SONUÇ</label>
          <div style={{ position: 'relative' }}>
            <select value={actionType} onChange={(e) => setActionType(e.target.value)} style={{ padding: '15px', borderRadius: '15px', border: '2px solid #eee', height: '52px', fontWeight: '700', width: '100%', appearance: 'none', outline: 'none' }}>
              <option value="telegram">Telegram Mesajı 🔔</option>
              <option value="gemini_summary">Gemini AI Özet 🤖</option>
              <option value="gemini_translate">Gemini AI Çeviri 🌍</option>
            </select>
            <div style={{ position: 'absolute', right: '15px', top: '50%', transform: 'translateY(-50%)', pointerEvents: 'none', color: '#00a0ff' }}><ChevronDown size={20} /></div>
          </div>
        </div>
        
        <button onClick={addRuleToBackend} style={{ backgroundColor: '#00a0ff', color: '#fff', padding: '15px', borderRadius: '15px', border: 'none', fontWeight: '900', cursor: 'pointer', height: '52px' }}>
          KURALI OLUŞTUR
        </button>
      
      </div>
    </div>
  );
}