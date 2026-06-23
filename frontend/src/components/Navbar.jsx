import React from 'react';

export default function Navbar({ isLoggedIn, setIsLoggedIn }) {
  return (
    <nav style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '20px 5%', borderBottom: '1px solid #eee', backgroundColor: '#fff' }}>
      <div style={{ fontWeight: '900', fontSize: '28px', color: '#000' }}>
        Harran<span style={{color: '#00a0ff'}}>IFTTT</span>
      </div>
      <button 
        onClick={() => setIsLoggedIn(!isLoggedIn)} 
        style={{ backgroundColor: '#000', color: '#fff', padding: '10px 25px', borderRadius: '40px', border: 'none', fontWeight: 'bold', cursor: 'pointer' }}
      >
        {isLoggedIn ? 'Çıkış Yap' : 'Giriş Yap'}
      </button>
    </nav>
  );
}