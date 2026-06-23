import React, { useState, useEffect } from 'react';
import Navbar from './components/Navbar.jsx';
import ExploreHeader from './components/ExploreHeader.jsx';
import RuleBuilder from './components/RuleBuilder.jsx';
import ActiveRules from './components/ActiveRules.jsx';
import AppletSetup from './components/AppletSetup.jsx';
import { appletsData, servicesData } from './data/mockData.jsx';

export default function App() {
  const [activeTab, setActiveTab] = useState('all');
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [selectedCategory, setSelectedCategory] = useState('Tüm Servisler');
  const [ruleName, setRuleName] = useState('');
  const [threshold, setThreshold] = useState(25);
  const [operator, setOperator] = useState('gt');
  const [triggerType, setTriggerType] = useState('');
  const [myRules, setMyRules] = useState([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [actionType, setActionType] = useState('telegram'); 
  const [selectedApplet, setSelectedApplet] = useState(null); 

  const fetchRules = async () => {
    try {
      const response = await fetch('http://127.0.0.1:8000/rules');
      if (response.ok) {
        const data = await response.json();
        setMyRules(data);
      }
    } catch (error) { console.error("Hata:", error); }
  };

  const deleteRule = async (id) => {
    try {
      const response = await fetch(`http://127.0.0.1:8000/rules/${id}`, { method: 'DELETE' });
      if (response.ok) fetchRules();
    } catch (error) { console.error("Hata:", error); }
  };

  useEffect(() => {
    let cancelled = false;

    const loadInitialRules = async () => {
      try {
        const response = await fetch('http://127.0.0.1:8000/rules');
        if (response.ok && !cancelled) {
          setMyRules(await response.json());
        }
      } catch (error) {
        console.error("Hata:", error);
      }
    };

    loadInitialRules();
    return () => { cancelled = true; };
  }, []);

  const addRuleToBackend = async () => {
  if (!ruleName || !triggerType) {
    return alert("⚠️ Lütfen kural adı ve tetikleyiciyi doldurun!");
  }

  const opSymbol =
    operator === 'gt' ? '>' :
    operator === 'lt' ? '<' :
    operator === 'eq' ? '==' :
    operator === 'gte' ? '>=' :
    '<=';

  const payload = {
    name: ruleName,
    trigger: `${triggerType} ${opSymbol} ${threshold}`,
    action: actionType,
  };

  console.log("FORM STATE:", {
    ruleName,
    triggerType,
    operator,
    threshold,
    actionType
  });

  console.log("BACKEND'E GİDEN PAYLOAD:", payload);

  try {
    const response = await fetch('http://127.0.0.1:8000/rules', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });

    if (response.ok) {
      alert("🚀 Kural başarıyla kaydedildi!");
      fetchRules();
    }
  } catch {
    alert("❌ Backend ulaşılamadı!");
  }
};

  const filteredApplets = appletsData.filter(app => {
    const query = searchQuery.toLowerCase();
    return app.title.toLowerCase().includes(query) || app.cat.toLowerCase().includes(query) || (app.service && app.service.toLowerCase().includes(query));
  });

  const filteredServices = selectedCategory === "Tüm Servisler" ? servicesData : servicesData.filter(s => s.cat === selectedCategory);

  const getRuleDisplayData = (rule) => {
    const rawTrigger = String(rule.trigger || "");
    const rawAction = String(rule.action || "");
    const rawTitle = String(rule.name || rule.title || "");

    const sectionLabelStyle = {
      fontSize: "13px",
      color: "#94a3b8",
      fontWeight: "800",
      letterSpacing: "0.3px"
    };

    const conditionStyle = {
      color: "#475569",
      fontWeight: "700",
      marginTop: "3px",
      lineHeight: "1.45"
    };

    const actionStyle = {
      color: "#1e3a8a",
      fontWeight: "800",
      marginTop: "3px",
      lineHeight: "1.45"
    };

    const cleanText = (text) => {
      return String(text || "")
        .split("|")[0]
        .replace(/^custom_/, "")
        .replace(/^applet_/, "")
        .replace(/^business_/, "")
        .replace(/^newsletter_url_.*/, "bülten makale takibi")
        .replace(/^blog_url_.*/, "blog haber takibi")
        .replace(/^email_from_/, "")
        .replace(/\s*(==|>=|<=|>|<)\s*.+$/, "")
        .replace(/_/g, " ")
        .trim();
    };

    const titleCase = (text) => {
      const cleaned = cleanText(text);
      if (!cleaned) return "";

      const specialWords = {
        "usd": "USD",
        "eur": "EUR",
        "tl": "TL",
        "ai": "AI",
        "api": "API",
        "mqtt": "MQTT",
        "gmail": "Gmail",
        "chatgpt": "ChatGPT",
        "gemini": "Gemini",
        "telegram": "Telegram",
        "linkedin": "LinkedIn",
        "notion": "Notion",
        "trello": "Trello",
        "spotify": "Spotify",
        "bitcoin": "Bitcoin"
      };

      return cleaned
        .split(" ")
        .filter(Boolean)
        .map((word) => {
          const lower = word.toLocaleLowerCase("tr-TR");

          if (specialWords[lower]) return specialWords[lower];
          if (lower.startsWith("chatgpt")) return word.replace(/^chatgpt/i, "ChatGPT");
          if (lower.startsWith("linkedin")) return word.replace(/^linkedin/i, "LinkedIn");
          if (lower.startsWith("gmail")) return word.replace(/^gmail/i, "Gmail");

          return lower.charAt(0).toLocaleUpperCase("tr-TR") + lower.slice(1);
        })
        .join(" ");
    };

    const renderDescription = (conditionText, actionText) => (
      <div style={{ display: "flex", flexDirection: "column", gap: "10px" }}>
        <div>
          <span style={sectionLabelStyle}>KOŞUL</span>
          <div style={conditionStyle}>{conditionText}</div>
        </div>

        <div>
          <span style={sectionLabelStyle}>EYLEM</span>
          <div style={actionStyle}>{actionText}</div>
        </div>

        <div
          style={{
            marginTop: "5px",
            display: "inline-block",
            width: "fit-content",
            padding: "6px 12px",
            borderRadius: "999px",
            backgroundColor: "#dcfce7",
            color: "#166534",
            fontSize: "13px",
            fontWeight: "900"
          }}
        >
          Aktif
        </div>
      </div>
    );

    const parseEmailRule = () => {
      const triggerParts = rawTrigger.split("|");
      const mainTrigger = triggerParts[0] || "";
      const keywordPart = triggerParts.find((part) => part.startsWith("keyword_"));

      const senderRaw = mainTrigger
        .replace("email_from_", "")
        .replace(/_/g, " ")
        .trim();

      const senderText =
        senderRaw && senderRaw !== "herhangi biri"
          ? `${senderRaw} adresinden gelen e-postalar`
          : "Yeni e-posta geldiğinde";

      const keyword = keywordPart
        ? keywordPart.replace("keyword_", "").replace(/_/g, " ").trim()
        : "";

      const conditionText = keyword
        ? `${senderText} içinde “${keyword}” kelimesi geçerse`
        : senderText;

      if (rawAction.includes("gmail_to_trello")) {
        return {
          icon: "📧",
          title: "Gmail → Trello",
          conditionText,
          actionText: "E-postayı Trello görev kartına dönüştür"
        };
      }

      if (rawAction.includes("gmail_to_notion")) {
        return {
          icon: "📧",
          title: "Gmail → Notion",
          conditionText,
          actionText: "E-postayı özetleyip Notion'a kaydet"
        };
      }

      return {
        icon: "📧",
        title: "Gmail E-posta Özeti",
        conditionText,
        actionText: "ChatGPT ile e-postayı özetle ve Telegram'a gönder"
      };
    };

    if (
      rawTrigger.includes("email_from_") ||
      rawAction.includes("chatgpt_email") ||
      rawAction.includes("gmail_to_notion") ||
      rawAction.includes("gmail_to_trello")
    ) {
      const emailDisplay = parseEmailRule();

      return {
        icon: emailDisplay.icon,
        title: emailDisplay.title,
        desc: renderDescription(emailDisplay.conditionText, emailDisplay.actionText)
      };
    }

    const getTriggerText = () => {
      if (rawTrigger.includes("weather")) return "Hava durumu koşulu sağlandığında";
      if (rawTrigger.includes("market")) return "Kripto / borsa koşulu sağlandığında";
      if (rawTrigger.includes("newsletter_url") || rawTrigger.includes("newsletter_url_added")) return "Bülten / makale linki girildiğinde";
      if (rawTrigger.includes("meeting_notes")) return "Toplantı notları girildiğinde";
      if (rawTrigger.includes("blog_url") || rawTrigger.includes("blog_url_added")) return "Blog / haber linki girildiğinde";
      if (rawTrigger.includes("instagram")) return "Instagram olayı gerçekleştiğinde";
      if (rawTrigger.includes("spotify")) return "Spotify Discover Weekly kontrol edildiğinde";
      if (rawTrigger.includes("notion_daily_summary")) return "Belirlenen saatte Notion görevleri kontrol edildiğinde";
      if (rawTrigger.includes("notion")) return "Notion güncellendiğinde";
      if (rawTrigger.includes("mqtt")) return "MQTT mesajı geldiğinde";
      if (rawTrigger.includes("business_")) return "İş aracı otomasyonu aktifleştirildiğinde";
      if (rawTrigger.includes("stripe") || rawTrigger.includes("payment")) return "Yeni ödeme alındığında";
      if (rawTrigger.includes("note_added")) return "Yeni not veya kişi bilgisi eklendiğinde";

      return `${titleCase(rawTrigger) || "Otomasyon koşulu"} gerçekleştiğinde`;
    };

    const getActionText = () => {
      if (rawAction === "telegram") return "Telegram mesajı gönder";
      if (rawAction.includes("gemini_weather")) return "Gemini ile hava durumu özeti oluştur";
      if (rawAction.includes("gemini_market")) return "Gemini ile piyasa özeti oluştur";
      if (rawAction.includes("translate_summary_telegram")) return "Türkçe özet oluşturup Telegram'a gönder";
      if (rawAction.includes("meeting_summary_telegram")) return "Toplantıyı özetleyip Telegram'a gönder";
      if (rawAction.includes("linkedin_post_telegram")) return "LinkedIn gönderisi oluşturup Telegram'a gönder";
      if (rawAction.includes("notion_daily_summary")) return "Notion görevlerini özetle ve bildir";
      if (rawAction.includes("save_contact_to_google")) return "Kişiyi Google Contacts'a kaydet ve bildir";
      if (rawAction.includes("notion")) return "Notion'a kayıt ekle";
      if (rawAction.includes("trello")) return "Trello kartı oluştur";
      if (rawAction.includes("business_")) return "İş aracı aksiyonunu çalıştır";
      if (rawAction.includes("mqtt")) return "MQTT mesajı gönder";

      return titleCase(rawAction) || "Aksiyon çalıştır";
    };

    const getIcon = () => {
      if (rawTrigger.includes("spotify")) return "🎵";
      if (rawTrigger.includes("weather")) return "🌤️";
      if (rawTrigger.includes("market")) return "📈";
      if (rawTrigger.includes("newsletter")) return "📰";
      if (rawTrigger.includes("meeting")) return "📝";
      if (rawTrigger.includes("blog")) return "💼";
      if (rawTrigger.includes("instagram")) return "📸";
      if (rawTrigger.includes("notion")) return "📝";
      if (rawTrigger.includes("trello")) return "🧩";
      if (rawTrigger.includes("mqtt")) return "📡";
      if (rawTrigger.includes("stripe") || rawTrigger.includes("payment")) return "💳";
      if (rawTrigger.includes("business_")) return "🛠️";
      return "⚙️";
    };

    const getTitle = () => {
      if (rawTrigger.includes("newsletter")) return "Bülten / Makale Özeti";
      if (rawTrigger.includes("meeting_notes")) return "Toplantı Notu Özeti";
      if (rawTrigger.includes("blog")) return "Blog → LinkedIn Gönderisi";
      if (rawAction.includes("gemini_weather")) return rawTitle ? titleCase(rawTitle) : "Hava Durumu Özeti";
      if (rawAction.includes("gemini_market")) return rawTitle ? titleCase(rawTitle) : "Piyasa Özeti";

      return titleCase(rawTitle || rawTrigger || "Özel Otomasyon");
    };

    return {
      icon: getIcon(),
      title: getTitle(),
      desc: renderDescription(getTriggerText(), getActionText())
    };
  };

  // --- KART TIKLAMA MANTIĞI BURADA ---
  const handleCardClick = (app) => {
    if (app.title === "Dış sistemden webhook event alma") {
      const webhookUrl = "http://127.0.0.1:8000/webhook/incoming";
      navigator.clipboard.writeText(webhookUrl).then(() => {
        alert(`✅ Webhook URL başarıyla kopyalandı!\n\nLinki kullanacağınız sisteme yapıştırın:\n${webhookUrl}`);
      });
      return; 
    }
    
    if (app.title.includes("Sıfırdan")) { 
      window.scrollTo({ top: 0, behavior: 'smooth' }); 
    } else { 
      setSelectedApplet(app); 
      window.scrollTo({ top: 0, behavior: 'smooth' }); 
    } 
  };

  return (
    <div style={{ backgroundColor: '#ffffff', minHeight: '100vh', width: '100vw', fontFamily: 'sans-serif', color: '#000000', overflowX: 'hidden' }}>
      <Navbar isLoggedIn={isLoggedIn} setIsLoggedIn={setIsLoggedIn} />
      {!selectedApplet && (
        <ExploreHeader activeTab={activeTab} setActiveTab={setActiveTab} searchQuery={searchQuery} setSearchQuery={setSearchQuery} selectedCategory={selectedCategory} setSelectedCategory={setSelectedCategory} />
      )}
      <main style={{ width: '90%', margin: '0 auto', paddingBottom: '100px', paddingTop: selectedApplet ? '50px' : '0' }}>
        <AppletSetup selectedApplet={selectedApplet} setSelectedApplet={setSelectedApplet} fetchRules={fetchRules} />
        {!selectedApplet && (
          <>
            {(activeTab !== 'services') && (
              <RuleBuilder setRuleName={setRuleName} triggerType={triggerType} setTriggerType={setTriggerType} setOperator={setOperator} setThreshold={setThreshold} actionType={actionType} setActionType={setActionType} addRuleToBackend={addRuleToBackend} />
            )}
            {(activeTab !== 'services') && (
              <ActiveRules myRules={myRules} deleteRule={deleteRule} getRuleDisplayData={getRuleDisplayData} />
            )}
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(320px, 1fr))', gap: '30px' }}>
              {(activeTab === 'all' || activeTab === 'applets') && filteredApplets.map((app, i) => (
                <div key={i} onClick={() => handleCardClick(app)} onMouseEnter={(e) => e.currentTarget.style.transform = 'scale(1.03)'} onMouseLeave={(e) => e.currentTarget.style.transform = 'scale(1)'} style={{ backgroundColor: app.color, color: app.color === '#f3f3f3' ? '#000' : '#fff', padding: '40px', borderRadius: '35px', minHeight: '320px', display: 'flex', flexDirection: 'column', justifyContent: 'space-between', border: '8px solid #00d166', cursor: 'pointer', transition: 'transform 0.2s ease' }}>
                  <div>
                    <div style={{ fontSize: '45px' }}>{app.icon}</div>
                    <div style={{ display: 'inline-flex', marginTop: '18px', padding: '7px 13px', borderRadius: '999px', backgroundColor: 'rgba(255, 255, 255, 0.2)', border: '1px solid rgba(255, 255, 255, 0.45)', fontSize: '14px', fontWeight: '900' }}>
                      {app.service || app.cat}
                    </div>
                  </div>
                  <h3 style={{ fontSize: '26px', fontWeight: '900' }}>{app.title}</h3>
                  <div style={{ fontSize: '16px', fontWeight: 'bold' }}>{app.users} users</div>
                </div>
              ))}
              {(activeTab === 'all' || activeTab === 'services') && filteredServices.map((ser, i) => (
                <div key={i} onClick={() => { setActiveTab('applets'); setSearchQuery(ser.name); }} onMouseEnter={(e) => e.currentTarget.style.transform = 'scale(1.05)'} onMouseLeave={(e) => e.currentTarget.style.transform = 'scale(1)'} style={{ backgroundColor: '#ffffff', padding: '60px 20px', borderRadius: '35px', textAlign: 'center', border: '6px solid #ff4ef0', cursor: 'pointer', transition: 'transform 0.2s ease-in-out' }}>
                  <div style={{ fontSize: '65px', marginBottom: '25px', display:'flex', justifyContent:'center'}}>{ser.icon}</div><div style={{ fontWeight: '900', fontSize: '24px', color: '#000' }}>{ser.name}</div><div style={{ color: '#888', fontSize: '13px', marginTop: '12px' }}>{ser.cat}</div>
                </div>
              ))}
            </div>
          </>
        )}
      </main>
    </div>
  );
}
