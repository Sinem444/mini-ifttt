import React from 'react';
import { X } from 'lucide-react';

export default function AppletSetup({ selectedApplet, setSelectedApplet, fetchRules }) {
  if (!selectedApplet) return null;

  const businessInputStyle = {
  width: "100%",
  padding: "15px",
  borderRadius: "15px",
  border: "2px solid #ddd",
  fontSize: "16px",
  outline: "none",
  backgroundColor: "#fff",
  color: "#111827",
  WebkitTextFillColor: "#111827",
  caretColor: "#2563eb",
  boxSizing: "border-box",
  fontWeight: "700"
};
  const businessTextareaStyle = {
  width: "100%",
  minHeight: "160px",
  padding: "18px",
  borderRadius: "18px",
  border: "2px solid #d1d5db",
  backgroundColor: "#ffffff",
  color: "#111827",
  WebkitTextFillColor: "#111827",
  caretColor: "#2563eb",
  fontSize: "18px",
  fontWeight: "700",
  lineHeight: "1.5",
  outline: "none",
  resize: "vertical",
  boxSizing: "border-box"
};

  const getInputValue = (id, fallback = "") => document.getElementById(id)?.value || fallback;

  const normalizeCalendarDate = (value) => {
    const raw = String(value || "").trim();
    if (!raw) return "";

    // Zaten HTML/Google uyumluysa: 2026-06-21
    if (/^\d{4}-\d{2}-\d{2}$/.test(raw)) return raw;

    // 21.06.2026 veya 21/06/2026 yazılırsa 2026-06-21 yap
    const match = raw.match(/^(\d{1,2})[./-](\d{1,2})[./-](\d{4})$/);
    if (match) {
      const day = match[1].padStart(2, "0");
      const month = match[2].padStart(2, "0");
      const year = match[3];
      return `${year}-${month}-${day}`;
    }

    return raw;
  };

  const normalizeCalendarTime = (value) => {
    const raw = String(value || "").trim();
    if (!raw) return "";

    // 10 veya 9 yazılırsa 10:00 / 09:00 yap
    if (/^\d{1,2}$/.test(raw)) {
      return `${raw.padStart(2, "0")}:00`;
    }

    // 10.30 veya 10-30 yazılırsa 10:30 yap
    const normalized = raw.replace(".", ":").replace("-", ":");
    const match = normalized.match(/^(\d{1,2}):(\d{1,2})$/);
    if (match) {
      return `${match[1].padStart(2, "0")}:${match[2].padStart(2, "0")}`;
    }

    return raw;
  };

  const getNotifyPayload = () => ({
    channel: getInputValue("businessNotifyChannel", "telegram"),
    notifyEmail: getInputValue("businessNotifyEmail", "")
  });

  const normalizeTitle = (text = "") => String(text || "")
    .toLocaleLowerCase("tr-TR")
    .replaceAll("ı", "i")
    .replaceAll("ğ", "g")
    .replaceAll("ü", "u")
    .replaceAll("ş", "s")
    .replaceAll("ö", "o")
    .replaceAll("ç", "c")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "");

  const isDailyCalendarSummary = (title = "") => {
    const key = normalizeTitle(title);
    return key.includes("bugunku takvimi") || key.includes("takvimi ai") || key.includes("gunluk takvim");
  };


  const makeRuleKey = (text) => {
    return String(text || "otomasyon")
      .toLocaleLowerCase("tr-TR")
      .replaceAll("ı", "i")
      .replaceAll("ğ", "g")
      .replaceAll("ü", "u")
      .replaceAll("ş", "s")
      .replaceAll("ö", "o")
      .replaceAll("ç", "c")
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .replace(/[^a-z0-9]+/g, "_")
      .replace(/^_+|_+$/g, "");
  };

  const saveAppletToActiveRules = async ({
    trigger,
    action,
    channel = "telegram"
  } = {}) => {
    const ruleKey = makeRuleKey(selectedApplet.title);

    return await fetch("http://127.0.0.1:8000/rules", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        name: selectedApplet.title,
        title: selectedApplet.title,
        trigger: trigger || `applet_${ruleKey} == 1`,
        action: action || "telegram",
        channel: channel
      }),
    });
  };
  

  // --- İŞ ARAÇLARI AKTİVASYON MANTIĞI (ANINDA ÇALIŞANLAR) ---
  const activateBusinessApplet = async () => {
    const basePayload = { title: selectedApplet.title, service: selectedApplet.service, ...getNotifyPayload() };
    let payload = { ...basePayload };

    if (
      selectedApplet.title.includes("Google Calendar'da yeni etkinlik") ||
      selectedApplet.title.includes("Google Calendar Etkinlik") ||
      selectedApplet.title.includes("Google Calendar etkinlik") ||
      (selectedApplet.title.includes("Google Calendar") && selectedApplet.title.includes("etkinlik"))
    ) {
      const eventTitle = (
        getInputValue("calendarEventTitle") ||
        getInputValue("calendarTitle") ||
        getInputValue("eventTitle")
      ).trim();

      const rawStartDateTime =
        getInputValue("calendarStartTime") ||
        getInputValue("calendarStart") ||
        getInputValue("startTime");

      const rawEndDateTime =
        getInputValue("calendarEndTime") ||
        getInputValue("calendarEnd") ||
        getInputValue("endTime");

      const calendarDate = normalizeCalendarDate(
        getInputValue("calendarDateText") ||
        getInputValue("calendarDate")
      );

      const startClock = normalizeCalendarTime(
        getInputValue("calendarStartText") ||
        getInputValue("calendarStartClock")
      );

      const endClock = normalizeCalendarTime(
        getInputValue("calendarEndText") ||
        getInputValue("calendarEndClock")
      );

      const startTime = rawStartDateTime || (calendarDate && startClock ? `${calendarDate}T${startClock}` : "");
      const endTime = rawEndDateTime || (calendarDate && endClock ? `${calendarDate}T${endClock}` : "");

      const description = (
        getInputValue("calendarDescription") ||
        getInputValue("eventDescription") ||
        ""
      ).trim();

      console.log("📅 Calendar Payload:", { eventTitle, startTime, endTime, description });

      if (!eventTitle) {
        alert("⚠️ Lütfen etkinlik başlığı gir!");
        return;
      }

      if (!startTime || !endTime) {
        alert("⚠️ Lütfen tarih, başlangıç saati ve bitiş saatini seç!");
        return;
      }

      payload = {
        ...payload,
        eventTitle,
        calendarTitle: eventTitle,
        startTime,
        calendarStart: startTime,
        calendarStartTime: startTime,
        endTime,
        calendarEnd: endTime,
        calendarEndTime: endTime,
        description,
        calendarDescription: description
      };
    } else if (isDailyCalendarSummary(selectedApplet.title)) {
      payload = { ...payload, calendarText: getInputValue("calendarText") };
    } else if (selectedApplet.title.includes("Toplantıdan 15 dakika")) {
      payload = { ...payload, meetingTitle: getInputValue("meetingTitle"), meetingTime: getInputValue("meetingTime"), reminderMessage: getInputValue("reminderMessage") };
    } else if (selectedApplet.title.includes("Yeni e-postaları AI")) {
      payload = { ...payload, gmailAddress: getInputValue("businessGmailAddress"), gmailPassword: getInputValue("businessGmailPassword"), targetSender: getInputValue("businessEmailSender", "herhangi_biri") };
    } else if (selectedApplet.title.includes("Belirli göndericiden")) {
      payload = { ...payload, gmailAddress: getInputValue("businessGmailAddress"), gmailPassword: getInputValue("businessGmailPassword"), targetSender: getInputValue("businessEmailSender"), notionPagePrefix: getInputValue("notionPagePrefix", "Gmail Notu") };
    } else if (selectedApplet.title.includes("Önemli e-postaları Trello")) {
      payload = { ...payload, gmailAddress: getInputValue("businessGmailAddress"), gmailPassword: getInputValue("businessGmailPassword"), targetSender: getInputValue("businessEmailSender", "herhangi_biri"), keyword: getInputValue("gmailKeyword", "urgent") };
    } else if (selectedApplet.title.includes("AI çıktısını Notion")) {
      payload = { ...payload, notionTitle: getInputValue("notionTitle"), notionContent: getInputValue("notionContent") };
    } else if (selectedApplet.title.includes("Yeni görevleri Notion")) {
      payload = { ...payload, taskTitle: getInputValue("notionTaskTitle"), taskDescription: getInputValue("notionTaskDescription"), taskStatus: getInputValue("notionTaskStatus", "To Do") };
    } else if (selectedApplet.title.includes("Notion görevlerini günlük")) {
      payload = { ...payload, summaryTime: getInputValue("notionSummaryTime", "09:00") };
    } else if (selectedApplet.title.includes("Yeni Trello kartı oluştur")) {
      payload = { ...payload, cardTitle: getInputValue("trelloCardTitle"), cardDescription: getInputValue("trelloCardDescription"), cardDueDate: getInputValue("trelloDueDate") };
    } else if (selectedApplet.title.includes("Trello kartı tamamlanınca")) {
      payload = { ...payload, completedCardTitle: getInputValue("completedCardTitle"), completedCardDescription: getInputValue("completedCardDescription") };
    } else if (selectedApplet.title.includes("Yeni Trello kartı atanırsa")) {
      payload = { ...payload, assignedPerson: getInputValue("assignedPerson"), assignedCardTitle: getInputValue("assignedCardTitle") };
    }

    const response = await fetch("http://127.0.0.1:8000/events", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ event_name: "business_tool_action", value: JSON.stringify(payload), source: "business_tools" })
    });

    if (response.ok) {
      const ruleResponse = await saveAppletToActiveRules({
        trigger: `business_${makeRuleKey(selectedApplet.title)} == 1`,
        action: "business_tool_action",
        channel: getInputValue("businessNotifyChannel", "telegram")
      });

      if (!ruleResponse.ok) {
        alert("⚠️ İş aracı çalıştı ama Aktif Kurallarım'a kaydedilemedi!");
        return;
      }

      alert("✅ İş aracı otomasyonu başarıyla çalıştırıldı ve Aktif Kurallarım'a kaydedildi!");
      fetchRules();
      setSelectedApplet(null);
    } else {
      alert("❌ İş aracı otomasyonu çalıştırılamadı!");
    }
  };

  // --- KİŞİLER (CONTACTS) AKTİVASYON MANTIĞI (GERÇEK IFTTT KURALI) ---
  const activateContactsApplet = async () => {
    // Eğer yeni kişi oluşturmaysa bu bir arka plan kuralıdır (Rule)
    if ((
      selectedApplet.title.includes("Yeni kişi oluşturma") ||
      selectedApplet.title.includes("Telegram'dan Rehbere") ||
      selectedApplet.title.includes("Rehbere Kayıt")
    )) {
      try {
        const response = await fetch("http://127.0.0.1:8000/rules", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ 
            name: selectedApplet.title,
            title: selectedApplet.title,
            trigger: "note_added", // Tetikleyici: Not eklendiğinde
            action: "save_contact_to_google", // Sonuç: Kişilerime kaydet ve Telegram at
            channel: "telegram"
          })
        });
        if (response.ok) {
          alert("🚀 Harika! Sistem arka planda notlarınızı dinlemeye başladı.");
          fetchRules();
          setSelectedApplet(null);
        } else alert("❌ Otomasyon çalıştırılamadı!");
      } catch { alert("❌ Backend ulaşılamadı!"); }
    } 
    // Google Contacts → Notion gerçek izleme otomasyonu
    else if (selectedApplet.title.includes("Notion’a kaydetme")) {
      const notifyPayload = getNotifyPayload();
      const payload = {
        title: selectedApplet.title,
        service: selectedApplet.service,
        mode: "start_google_contacts_watch",
        targetDatabase: getInputValue("targetNotionPage"),
        ...notifyPayload
      };

      try {
        const response = await fetch("http://127.0.0.1:8000/events", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            event_name: "contacts_action",
            value: JSON.stringify(payload),
            source: "contacts_tools",
            channel: notifyPayload.channel
          })
        });

        const result = await response.json().catch(() => ({}));

        if (response.ok && result.ok !== false) {
          alert("✅ Google Contacts → Notion izleme aktif! Bundan sonra eklenen yeni kişiler Notion'a düşecek.");
          fetchRules();
          setSelectedApplet(null);
        } else {
          alert("❌ Otomasyon başlatılamadı: " + (result.message || "Bilinmeyen hata"));
        }
      } catch {
        alert("❌ Backend ulaşılamadı!");
      }
    }
  };

  // --- FORMLAR ---
  const renderBusinessNotifyBlock = () => (
    <div style={{ marginTop: "20px", backgroundColor: "#fff", padding: "20px", borderRadius: "18px", border: "2px solid #e5e7eb" }}>
      <h4 style={{ marginTop: 0, fontSize: "17px", fontWeight: "900" }}>Bildirim Ayarı</h4>
      <label style={{ fontWeight: "bold", display: "block", marginBottom: "8px", color: "#555" }}>Sonucu nereye gönderelim?</label>
      <select id="businessNotifyChannel" style={businessInputStyle}>
        <option value="telegram">Telegram bildirimi gönder</option>
        <option value="email">E-posta olarak gönder</option>
      </select>
      <label style={{ fontWeight: "bold", display: "block", marginTop: "15px", marginBottom: "8px", color: "#555" }}>E-posta seçilirse gönderilecek adres</label>
      <input id="businessNotifyEmail" type="email" placeholder="ornek@gmail.com" style={businessInputStyle} />
    </div>
  );

  const renderGmailCredentialBlock = () => (
    <div style={{ backgroundColor: "#fff3cd", padding: "18px", borderRadius: "18px", border: "1px solid #ffeeba", marginBottom: "20px" }}>
      <p style={{ margin: 0, color: "#856404", fontSize: "14px", lineHeight: "1.5" }}>🔒 Gmail için normal şifre değil, Google hesabından alınan 16 haneli Uygulama Şifresi kullanılmalı.</p>
      <label style={{ fontWeight: "bold", display: "block", marginTop: "15px", marginBottom: "8px", color: "#555" }}>Gmail adresin</label>
      <input id="businessGmailAddress" type="email" placeholder="ornek@gmail.com" style={businessInputStyle} />
      <label style={{ fontWeight: "bold", display: "block", marginTop: "15px", marginBottom: "8px", color: "#555" }}>Gmail uygulama şifren</label>
      <input id="businessGmailPassword" type="password" placeholder="16 haneli uygulama şifresi" style={businessInputStyle} />
    </div>
  );

  const renderBusinessSetup = () => {
    return (
      <div style={{ display: "flex", flexDirection: "column", gap: "20px" }}>
        {(
          selectedApplet.title.includes("Google Calendar'da yeni etkinlik") ||
          selectedApplet.title.includes("Google Calendar Etkinlik") ||
          selectedApplet.title.includes("Google Calendar etkinlik") ||
          (selectedApplet.title.includes("Google Calendar") && selectedApplet.title.includes("etkinlik"))
        ) && (
          <>
            <label style={{ fontWeight: "bold", display: "block", marginBottom: "8px", color: "#555" }}>
              Etkinlik Başlığı 📅
            </label>
            <input
              id="calendarEventTitle"
              type="text"
              placeholder="Örn: Final sınavı"
              style={businessInputStyle}
            />

            <label style={{ fontWeight: "bold", display: "block", marginBottom: "8px", marginTop: "16px", color: "#555" }}>
              Etkinlik Tarihi
            </label>
            <input
              id="calendarDateText"
              type="text"
              placeholder="Örn: 2026-06-21"
              style={businessInputStyle}
            />

            <label style={{ fontWeight: "bold", display: "block", marginBottom: "8px", marginTop: "16px", color: "#555" }}>
              Başlangıç Saati
            </label>
            <input
              id="calendarStartText"
              type="text"
              placeholder="Örn: 10:00"
              style={businessInputStyle}
            />

            <label style={{ fontWeight: "bold", display: "block", marginBottom: "8px", marginTop: "16px", color: "#555" }}>
              Bitiş Saati
            </label>
            <input
              id="calendarEndText"
              type="text"
              placeholder="Örn: 12:00"
              style={businessInputStyle}
            />

            <label style={{ fontWeight: "bold", display: "block", marginBottom: "8px", marginTop: "16px", color: "#555" }}>
              Açıklama
            </label>
            <textarea
              id="calendarDescription"
              placeholder="Etkinlik açıklaması..."
              style={businessTextareaStyle}
            />

            <div style={{ backgroundColor: "#eef2ff", padding: "15px", borderRadius: "15px", color: "#3730a3", lineHeight: "1.6" }}>
              Bu otomasyon girdiğin başlık, tarih ve saat bilgileriyle Google Calendar etkinlik linki oluşturur ve sonucu Telegram üzerinden gönderir.
            </div>

            {renderBusinessNotifyBlock()}
          </>
        )}
        {isDailyCalendarSummary(selectedApplet.title) && (<><label style={{ fontWeight: "bold" }}>Bugünkü takvim / etkinlik listesi</label><textarea id="calendarText" style={businessTextareaStyle} />{renderBusinessNotifyBlock()}</>)}
        {selectedApplet.title.includes("Toplantıdan 15 dakika") && (<><label style={{ fontWeight: "bold" }}>Toplantı adı</label><input id="meetingTitle" style={businessInputStyle} /><label style={{ fontWeight: "bold" }}>Toplantı zamanı</label><input id="meetingTime" type="datetime-local" style={businessInputStyle} /><label style={{ fontWeight: "bold" }}>Hatırlatma mesajı</label><textarea id="reminderMessage" style={businessTextareaStyle} />{renderBusinessNotifyBlock()}</>)}
        {selectedApplet.title.includes("Yeni e-postaları AI") && (<>{renderGmailCredentialBlock()}<label style={{ fontWeight: "bold" }}>Hangi gönderici takip edilsin?</label><input id="businessEmailSender" style={businessInputStyle} />{renderBusinessNotifyBlock()}</>)}
        {selectedApplet.title.includes("Belirli göndericiden") && (<>{renderGmailCredentialBlock()}<label style={{ fontWeight: "bold" }}>Takip edilecek gönderici</label><input id="businessEmailSender" style={businessInputStyle} /><label style={{ fontWeight: "bold" }}>Notion sayfa başlığı ön eki</label><input id="notionPagePrefix" style={businessInputStyle} />{renderBusinessNotifyBlock()}</>)}
        {selectedApplet.title.includes("Önemli e-postaları Trello") && (<>{renderGmailCredentialBlock()}<label style={{ fontWeight: "bold" }}>Takip edilecek gönderici</label><input id="businessEmailSender" style={businessInputStyle} /><label style={{ fontWeight: "bold" }}>Önemli anahtar kelime</label><input id="gmailKeyword" style={businessInputStyle} />{renderBusinessNotifyBlock()}</>)}
        {selectedApplet.title.includes("AI çıktısını Notion") && (<><label style={{ fontWeight: "bold" }}>Notion sayfa başlığı</label><input id="notionTitle" style={businessInputStyle} /><label style={{ fontWeight: "bold" }}>Kaydedilecek içerik</label><textarea id="notionContent" style={businessTextareaStyle} />{renderBusinessNotifyBlock()}</>)}
        {selectedApplet.title.includes("Yeni görevleri Notion") && (<><label style={{ fontWeight: "bold" }}>Görev başlığı</label><input id="notionTaskTitle" style={businessInputStyle} /><label style={{ fontWeight: "bold" }}>Görev açıklaması</label><textarea id="notionTaskDescription" style={businessTextareaStyle} /><label style={{ fontWeight: "bold" }}>Durum</label><select id="notionTaskStatus" style={businessInputStyle}><option value="To Do">To Do</option><option value="In Progress">In Progress</option><option value="Done">Done</option></select>{renderBusinessNotifyBlock()}</>)}
        {selectedApplet.title.includes("Notion görevlerini günlük") && (<><label style={{ fontWeight: "bold" }}>Her gün saat kaçta özet gelsin?</label><input id="notionSummaryTime" type="time" style={businessInputStyle} /><div style={{ backgroundColor: "#eef2ff", padding: "15px", borderRadius: "15px", color: "#3730a3" }}>Bu otomasyon Notion veritabanındaki görevleri okuyup günlük özet üretmek için kullanılacak.</div>{renderBusinessNotifyBlock()}</>)}
        {selectedApplet.title.includes("Yeni Trello kartı oluştur") && (<><label style={{ fontWeight: "bold" }}>Kart başlığı</label><input id="trelloCardTitle" style={businessInputStyle} /><label style={{ fontWeight: "bold" }}>Kart açıklaması</label><textarea id="trelloCardDescription" style={businessTextareaStyle} /><label style={{ fontWeight: "bold" }}>Son tarih</label><input id="trelloDueDate" type="datetime-local" style={businessInputStyle} />{renderBusinessNotifyBlock()}</>)}
        {selectedApplet.title.includes("Trello kartı tamamlanınca") && (<><label style={{ fontWeight: "bold" }}>Tamamlanan kart başlığı</label><input id="completedCardTitle" style={businessInputStyle} /><label style={{ fontWeight: "bold" }}>Kart açıklaması / çıktı</label><textarea id="completedCardDescription" style={businessTextareaStyle} />{renderBusinessNotifyBlock()}</>)}
        {selectedApplet.title.includes("Yeni Trello kartı atanırsa") && (<><label style={{ fontWeight: "bold" }}>Atanan kişi</label><input id="assignedPerson" style={businessInputStyle} /><label style={{ fontWeight: "bold" }}>Kart başlığı</label><input id="assignedCardTitle" style={businessInputStyle} />{renderBusinessNotifyBlock()}</>)}
      </div>
    );
  };

  const renderContactsSetup = () => {
    const isTelegramRehber =
      selectedApplet.title.includes("Yeni kişi oluşturma") ||
      selectedApplet.title.includes("Telegram'dan Rehbere") ||
      selectedApplet.title.includes("Rehbere Kayıt");

    const isContactsToNotion =
      selectedApplet.title.includes("Notion’a kaydetme") ||
      selectedApplet.title.includes("Notion'a kaydetme");

    return (
      <div style={{ display: "flex", flexDirection: "column", gap: "20px" }}>
        {isTelegramRehber && (
          <>
            <div style={{
              background: "linear-gradient(135deg, #eef6ff, #f8fbff)",
              padding: "26px",
              borderRadius: "22px",
              border: "2px solid #bfdbfe",
              boxShadow: "0 12px 30px rgba(37, 99, 235, 0.10)",
              marginTop: "10px"
            }}>
              <h4 style={{
                margin: "0 0 14px 0",
                color: "#174ea6",
                fontSize: "22px",
                fontWeight: "900"
              }}>
                📇 Nasıl çalışır?
              </h4>

              <p style={{
                color: "#1e3a8a",
                fontSize: "16px",
                margin: "0 0 14px 0",
                lineHeight: "1.7",
                fontWeight: "600"
              }}>
                Bu otomasyon aktif edildiğinde Mini IFTTT, Telegram üzerinden gelen kişi bilgilerini takip eder.
                Ad-soyad ve telefon numarası içeren mesajları algılar, kişiyi Google Rehber'e kaydeder
                ve işlem sonucunu Telegram bildirimi olarak gönderir.
              </p>

              <div style={{
                backgroundColor: "#ffffff",
                border: "1px dashed #60a5fa",
                borderRadius: "16px",
                padding: "16px",
                marginTop: "16px",
                color: "#0f172a"
              }}>
                <strong>Örnek Telegram mesajı:</strong>
                <div style={{
                  marginTop: "8px",
                  fontWeight: "800",
                  color: "#2563eb",
                  fontSize: "16px"
                }}>
                  Ekle :Ayşe Yılmaz 0555 123 45 67
                  ("Ekle:" yazmazsanız olmaz" )
                </div>
              </div>

              <p style={{
                color: "#475569",
                fontSize: "15px",
                margin: "16px 0 0 0",
                lineHeight: "1.6"
              }}>
                Not: Bu özellik arka planda çalışır. Bağlantıyı aktifleştirdikten sonra Telegram'a kişi bilgisi göndererek test edebilirsin.
              </p>
            </div>

            {renderBusinessNotifyBlock()}
          </>
        )}

        {isContactsToNotion && (
          <>
            <label style={{ fontWeight: "bold", display: "block", marginBottom: "8px", color: "#555" }}>
              Hedef Notion Sayfası / Veritabanı
            </label>

            <input
              id="targetNotionPage"
              placeholder="Örn: Müşteri Rehberi"
              style={businessInputStyle}
            />

            <div style={{
              backgroundColor: "#eef2ff",
              padding: "15px",
              borderRadius: "15px",
              color: "#3730a3",
              marginTop: "10px",
              lineHeight: "1.6"
            }}>
              Bu otomasyon aktifleştirildiğinde mevcut Google Contacts kişilerin başlangıç listesi alınır.
              Bundan sonra Google Contacts'a eklediğin yeni kişiler otomatik olarak Notion'a kaydedilir
              ve Telegram bildirimi gönderilir.
            </div>

            {renderBusinessNotifyBlock()}
          </>
        )}
      </div>
    );
  };

  const renderDeveloperSetupInfo = () => {
    const title = selectedApplet?.title || "";

    const panelStyle = {
      background: "linear-gradient(135deg, #ecfdf5, #f8fffb)",
      border: "2px solid #22c55e",
      borderRadius: "24px",
      padding: "24px",
      color: "#0f172a",
      lineHeight: "1.6",
      boxShadow: "0 14px 32px rgba(34, 197, 94, 0.12)"
    };

    const infoBoxStyle = {
      backgroundColor: "#ffffff",
      border: "1px dashed #22c55e",
      borderRadius: "16px",
      padding: "16px",
      color: "#14532d",
      lineHeight: "1.7",
      fontSize: "15px",
      fontWeight: "700"
    };

    const labelStyle = {
      fontWeight: "900",
      display: "block",
      marginBottom: "8px",
      color: "#14532d"
    };

    const commandStyle = {
      backgroundColor: "#0f172a",
      color: "#dcfce7",
      borderRadius: "14px",
      padding: "14px",
      fontSize: "14px",
      fontWeight: "800",
      overflowX: "auto",
      whiteSpace: "nowrap"
    };

    const cloudflareHelp = (
      <div style={infoBoxStyle}>
        <strong>Cloudflare Tunnel akışı:</strong>
        <br />1. Backend çalışır: <b>http://127.0.0.1:8000</b>
        <br />2. Terminalde Cloudflare Tunnel açılır.
        <br />3. Çıkan <b>https://...trycloudflare.com</b> linki GitHub Payload URL olarak kullanılır.
        <br />4. GitHub issue açılınca event Mini IFTTT backend'e gelir ve seçtiğin kartın aksiyonu çalışır.
        <div style={commandStyle}>cloudflared tunnel --url http://127.0.0.1:8000</div>
      </div>
    );

    if (title.includes("Dış sistemden webhook event alma")) {
      return (
        <div style={{ display: "flex", flexDirection: "column", gap: "18px" }}>
          <div style={panelStyle}>
            <h4 style={{ margin: "0 0 12px 0", color: "#15803d", fontSize: "22px", fontWeight: "900" }}>
              🔗 Cloudflare Tunnel ile Webhook Event Alma
            </h4>
            <p style={{ margin: 0, fontSize: "16px", fontWeight: "700", color: "#166534" }}>
              Bu kart, dış sistemlerden gelen webhook eventlerini Mini IFTTT backend'ine taşır. Local backend dış dünyaya kapalı olduğu için
              Cloudflare Tunnel ile geçici bir public URL oluşturulur.
            </p>
          </div>

          <label style={labelStyle}>Local Backend Webhook URL</label>
          <input id="webhookLocalUrl" readOnly defaultValue="http://127.0.0.1:8000/webhook/incoming" style={businessInputStyle} />

          <label style={labelStyle}>Cloudflare Public Webhook URL</label>
          <input
            id="webhookPublicUrl"
            placeholder="Örn: https://xxxxx.trycloudflare.com/webhook/incoming"
            style={businessInputStyle}
          />

          <label style={labelStyle}>Test Mesajı</label>
          <textarea
            id="webhookTestMessage"
            defaultValue="Webhook testi başarıyla çalıştı."
            style={businessTextareaStyle}
          />

          {cloudflareHelp}
        </div>
      );
    }

    if (title.includes("Yeni GitHub issue açılınca Telegram")) {
      return (
        <div style={{ display: "flex", flexDirection: "column", gap: "18px" }}>
          <div style={panelStyle}>
            <h4 style={{ margin: "0 0 12px 0", color: "#15803d", fontSize: "22px", fontWeight: "900" }}>
              🐙 GitHub Issue → Cloudflare Tunnel → Telegram
            </h4>
            <p style={{ margin: 0, fontSize: "16px", fontWeight: "700", color: "#166534" }}>
              GitHub reposunda yeni issue açıldığında GitHub webhook'u Cloudflare Tunnel URL'sine gönderir.
              Mini IFTTT backend issue bilgilerini okuyup Telegram bildirimi üretir.
            </p>
          </div>

          <label style={labelStyle}>GitHub Repository URL</label>
          <input id="githubRepoUrl" placeholder="Örn: https://github.com/Sinem444/harran-test" style={businessInputStyle} />

          <label style={labelStyle}>GitHub Payload URL (yalnızca Telegram)</label>
          <input
            id="githubPayloadUrl"
            placeholder="Örn: https://xxxxx.trycloudflare.com/webhook/github/issues/telegram"
            style={businessInputStyle}
          />

          <label style={labelStyle}>Test Issue Başlığı</label>
          <input id="githubTestIssueTitle" placeholder="Örn: README ekran görüntüleri eksik" style={businessInputStyle} />

          <div style={infoBoxStyle}>
            <strong>GitHub Settings'te böyle doldur:</strong>
            <br />Payload URL: <b>Cloudflare linki + /webhook/github/issues/telegram</b>
            <br />Content type: <b>application/json</b>
            <br />Events: <b>Let me select individual events → Issues</b>
            <br />Secret: boş bırakılabilir.
          </div>

          {cloudflareHelp}
        </div>
      );
    }

    if (title.includes("Yeni GitHub issue açılınca Trello kartı")) {
      return (
        <div style={{ display: "flex", flexDirection: "column", gap: "18px" }}>
          <div style={panelStyle}>
            <h4 style={{ margin: "0 0 12px 0", color: "#15803d", fontSize: "22px", fontWeight: "900" }}>
              🐙 GitHub Issue → Cloudflare Tunnel → Trello Kartı
            </h4>
            <p style={{ margin: 0, fontSize: "16px", fontWeight: "700", color: "#166534" }}>
              GitHub issue eventleri Cloudflare Tunnel üzerinden backend'e gelir. Mini IFTTT issue başlığını,
              repo bilgisini ve issue linkini kullanarak Trello panosunda görev kartı oluşturur.
            </p>
          </div>

          <label style={labelStyle}>GitHub Repository URL</label>
          <input id="githubRepoUrl" placeholder="Örn: https://github.com/Sinem444/harran-test" style={businessInputStyle} />

          <label style={labelStyle}>GitHub Payload URL (yalnızca Trello)</label>
          <input
            id="githubPayloadUrl"
            placeholder="Örn: https://xxxxx.trycloudflare.com/webhook/github/issues/trello"
            style={businessInputStyle}
          />

          <label style={labelStyle}>Trello Pano / Liste Bilgisi</label>
          <input
            id="trelloBoardLink"
            placeholder="Örn: https://trello.com/b/PL5Smkal/harran-ifttt-tasks"
            style={businessInputStyle}
          />

          <label style={labelStyle}>Test Issue Başlığı</label>
          <input id="githubTestIssueTitle" placeholder="Örn: Login ekranında hata var" style={businessInputStyle} />

          <div style={infoBoxStyle}>
            <strong>Trello için backend .env kontrolü:</strong>
            <br />TRELLO_API_KEY, TRELLO_API_TOKEN, TRELLO_LIST_ID ve TRELLO_BOARD_URL dolu olmalı.
          </div>

          {cloudflareHelp}
        </div>
      );
    }

    if (title.includes("GitHub issue veya Webhook event gelince Trello")) {
      return (
        <div style={{ display: "flex", flexDirection: "column", gap: "18px" }}>
          <div style={panelStyle}>
            <h4 style={{ margin: "0 0 12px 0", color: "#15803d", fontSize: "22px", fontWeight: "900" }}>
              🔗 GitHub / Webhook Event → Cloudflare Tunnel → Trello
            </h4>
            <p style={{ margin: 0, fontSize: "16px", fontWeight: "700", color: "#166534" }}>
              Bu kart hem GitHub issue eventlerini hem de genel webhook eventlerini Trello kartına dönüştürür.
              Cloudflare Tunnel, dış sistemlerin local backend'e ulaşmasını sağlar.
            </p>
          </div>

          <label style={labelStyle}>Cloudflare Payload URL</label>
          <input
            id="webhookPublicUrl"
            placeholder="Örn: https://xxxxx.trycloudflare.com/webhook/incoming"
            style={businessInputStyle}
          />

          <label style={labelStyle}>Event Kaynağı</label>
          <select id="developerEventSource" style={businessInputStyle} defaultValue="github_issue">
            <option value="github_issue">GitHub Issue</option>
            <option value="generic_webhook">Genel Webhook Event</option>
          </select>

          <label style={labelStyle}>Trello Pano / Liste Bilgisi</label>
          <input
            id="trelloBoardLink"
            placeholder="Örn: https://trello.com/b/PL5Smkal/harran-ifttt-tasks"
            style={businessInputStyle}
          />

          <label style={labelStyle}>Test Kart Başlığı</label>
          <input id="webhookTestCardTitle" placeholder="Örn: Webhook ile gelen görev Trello'ya aktarıldı" style={businessInputStyle} />

          {cloudflareHelp}
        </div>
      );
    }

    return (
      <p style={{ color: "#666", fontSize: "16px", fontWeight: "500" }}>
        Bu otomasyon için ekstra ayar gerekmiyor. Sadece aktifleştirmeniz yeterli!
      </p>
    );
  };

  const handleActivation = async () => {
    // 1. ADIM: STRIPE SİMÜLASYONU EKLEYELİM
    if (selectedApplet.title.includes("Yeni ödeme alındığında")) {
      const response = await fetch("http://127.0.0.1:8000/events", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          event_name: "Stripe_Odeme_Testi", 
          value: '{"amount": 1500, "currency": "TRY"}'
        })
      });
      if (response.ok) {
        const ruleResponse = await saveAppletToActiveRules({
          trigger: "stripe_payment_received == 1",
          action: "telegram",
          channel: "telegram"
        });

        if (!ruleResponse.ok) {
          alert("⚠️ Ödeme simülasyonu çalıştı ama Aktif Kurallarım'a kaydedilemedi!");
          return;
        }

        alert("💰 Simülasyon başlatıldı ve Aktif Kurallarım'a kaydedildi!");
        fetchRules();
        setSelectedApplet(null);
      }
      return; // İşlem bitti, aşağıdakilere geçme
    }
    
    // 1. İŞ ARAÇLARI
    if (selectedApplet.cat === "İş araçları") {
      await activateBusinessApplet();
      return;
    }

    // 2. KİŞİLER (CONTACTS)
    if (selectedApplet.cat === "Kişiler") {
      await activateContactsApplet();
      return;
    }

    // 3. GELİŞTİRİCİ ARAÇLARI - GITHUB ISSUE AKIŞLARI
    if (selectedApplet.title.includes("Yeni GitHub issue açılınca Telegram")) {
      const ruleResponse = await saveAppletToActiveRules({
        trigger: "github_issue_opened == 1",
        action: "send_telegram_notification",
        channel: "telegram"
      });

      if (!ruleResponse.ok) {
        alert("❌ GitHub → Telegram otomasyonu kaydedilemedi!");
        return;
      }

      alert("✅ GitHub issue → Telegram otomasyonu aktif edildi!");
      fetchRules();
      setSelectedApplet(null);
      return;
    }

    if (selectedApplet.title.includes("Yeni GitHub issue açılınca Trello kartı")) {
      const ruleResponse = await saveAppletToActiveRules({
        trigger: "github_issue_opened == 1",
        action: "create_trello_card",
        channel: "trello"
      });

      if (!ruleResponse.ok) {
        alert("❌ GitHub → Trello otomasyonu kaydedilemedi!");
        return;
      }

      alert("✅ GitHub issue → Trello otomasyonu aktif edildi!");
      fetchRules();
      setSelectedApplet(null);
      return;
    }
    
    // 4. GELİŞTİRİCİ ARAÇLARI - DIŞ SİSTEME WEBHOOK REQUEST GÖNDERME
    if (
      selectedApplet.title.includes("Başka bir sisteme webhook request") ||
      selectedApplet.title.includes("webhook request gönderme")
    ) {
      const targetUrl = document.getElementById("outgoingWebhookUrl")?.value || "";
      const message = document.getElementById("outgoingWebhookMessage")?.value || "Mini IFTT webhook testi başarılı.";
      const status = document.getElementById("outgoingWebhookStatus")?.value || "success";

      if (!targetUrl) {
        alert("⚠️ Lütfen hedef webhook URL gir!");
        return;
      }

      try {
        const response = await fetch("http://127.0.0.1:8000/developer/send-webhook", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            targetUrl,
            message,
            status,
            source: "Mini IFTTT Developer Tools"
          })
        });

        const result = await response.json().catch(() => ({}));

        if (response.ok && result.ok !== false) {
          await saveAppletToActiveRules({
            trigger: "developer_outgoing_webhook == 1",
            action: "send_webhook_request",
            channel: "webhook"
          });

          alert("✅ Webhook request dış sisteme gönderildi!");
          fetchRules();
          setSelectedApplet(null);
        } else {
          alert("❌ Webhook gönderilemedi: " + (result.message || result.error || "Bilinmeyen hata"));
        }
      } catch {
        alert("❌ Backend ulaşılamadı veya webhook gönderilemedi!");
      }

      return;
    }

    // 3. KANAL SEÇİMİ VE DİĞERLERİ
    const channel = document.getElementById('notifyChannel')?.value || "telegram";
    

    const instantAutomation = (() => {
  if (selectedApplet.title.includes("İngilizce bültenleri")) {
    return {
      inputId: "urlSelect",
      eventName: "link_ozetle",
      trigger: "newsletter_url_added == 1",
      action: "translate_summary_telegram",
      emptyMessage: "⚠️ Lütfen bülten / makale linki gir!",
      successMessage: "🚀 Bülten otomasyonu aktif edildi ve ilk özet Telegram'a gönderildi!"
    };
  }

  if (selectedApplet.title.includes("Toplantı notlarını")) {
    return {
      inputId: "meetingNotes",
      eventName: "toplanti_ozetle",
      trigger: "meeting_notes_added == 1",
      action: "meeting_summary_telegram",
      emptyMessage: "⚠️ Lütfen toplantı notlarını gir!",
      successMessage: "🚀 Toplantı notu otomasyonu aktif edildi ve ilk özet Telegram'a gönderildi!"
    };
  }

  if (selectedApplet.title.includes("Blog yazılarından")) {
    return {
      inputId: "linkedinUrl",
      eventName: "linkedin_olustur",
      trigger: "blog_url_added == 1",
      action: "linkedin_post_telegram",
      emptyMessage: "⚠️ Lütfen blog / haber linki gir!",
      successMessage: "🚀 Blog otomasyonu aktif edildi ve ilk LinkedIn gönderisi Telegram'a gönderildi!"
    };
  }

  return null;
})();

if (instantAutomation) {
  const value = document.getElementById(instantAutomation.inputId)?.value || "";

  if (!value.trim()) {
    alert(instantAutomation.emptyMessage);
    return;
  }

  const ruleRes = await fetch("http://127.0.0.1:8000/rules", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      name: selectedApplet.title,
      title: selectedApplet.title,
      trigger: instantAutomation.trigger,
      action: instantAutomation.action,
      channel: channel
    }),
  });

  const eventRes = await fetch("http://127.0.0.1:8000/events", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      event_name: instantAutomation.eventName,
      value: value,
      channel: channel
    }),
  });

  if (ruleRes.ok && eventRes.ok) {
    alert(instantAutomation.successMessage);
    fetchRules();
    setSelectedApplet(null);
  } else {
    alert("❌ Otomasyon çalıştırılamadı!");
  }

  return;
}


    if (selectedApplet.title.includes("İngilizce bültenleri") || selectedApplet.title.includes("Toplantı notlarını") || selectedApplet.title.includes("Blog yazılarından")) {
      let eventName = "";
      let eventValue = "";
      if (selectedApplet.title.includes("İngilizce bültenleri")) { eventName = "link_ozetle"; eventValue = document.getElementById('urlSelect').value; } 
      else if (selectedApplet.title.includes("Toplantı notlarını")) { eventName = "toplanti_ozetle"; eventValue = document.getElementById('meetingNotes').value; } 
      else if (selectedApplet.title.includes("Blog yazılarından")) { eventName = "linkedin_olustur"; eventValue = document.getElementById('linkedinUrl').value; }
      
      const res = await fetch('http://127.0.0.1:8000/events', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ event_name: eventName, value: eventValue, channel: channel }) });
      if (res.ok) alert("✅ Görev gönderildi!");
      return; 
    }

    let ruleName = selectedApplet.title;
let ruleTrigger = "";
let ruleAction = "";

if (selectedApplet.title.includes("Hava durumunu")) {
  const city = document.getElementById("citySelect")?.value || "Istanbul";
  const time = document.getElementById("timeSelect")?.value || "12:00";

  ruleTrigger = "weather == 1";
  ruleAction = `gemini_weather_${city}_${time}`;

} else if (
  selectedApplet.title.includes("Kripto") ||
  selectedApplet.title.includes("Borsa")
) {
  ruleTrigger = "market == 1";
  ruleAction = "gemini_market_summary";

} else if (
  selectedApplet.title.includes("e-postaları") ||
  selectedApplet.title.includes("e-posta")
) {
  const sender = document.getElementById("emailSender")?.value || "herhangi_biri";
  const myEmail = document.getElementById("myEmail")?.value || "";
  const myPassword = document.getElementById("myPassword")?.value || "";

  ruleTrigger = `email_from_${sender}`;
  ruleAction = `chatgpt_email_${channel}_${myEmail}_${myPassword}`;

} else if (selectedApplet.title.includes("Instagram")) {
  ruleTrigger = "instagram_new_post == 1";
  ruleAction = "telegram";

} else if (selectedApplet.title.includes("Website") || selectedApplet.title.includes("Web")) {
  ruleTrigger = "website_changed == 1";
  ruleAction = "telegram";

} else if (selectedApplet.title.includes("Notion")) {
  ruleTrigger = "notion_updated == 1";
  ruleAction = "telegram";

} else if (selectedApplet.title.includes("MQTT")) {
  ruleTrigger = "mqtt_message == 1";
  ruleAction = "telegram";

} else {
  ruleTrigger = `custom_${selectedApplet.title.toLowerCase().replaceAll(" ", "_")} == 1`;
  ruleAction = "telegram";
}

console.log("APPLET'TEN OLUŞAN KURAL:", {
  name: ruleName,
  trigger: ruleTrigger,
  action: ruleAction,
});

    const res = await fetch('http://127.0.0.1:8000/rules', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          name: ruleName,
          title: ruleName,
          trigger: ruleTrigger,
          action: ruleAction,
          channel: channel
        }),
    });

    if (res.ok) {
        alert("🚀 Otomasyon başarıyla aktif edildi!");
        fetchRules();
        setSelectedApplet(null);
    }
  };

  return (
    <div style={{ backgroundColor: '#fff', padding: '50px', borderRadius: '40px', boxShadow: '0 20px 40px rgba(0,0,0,0.08)', border: `6px solid ${selectedApplet.color}`, maxWidth: '800px', margin: '0 auto' }}>
      <button onClick={() => setSelectedApplet(null)} style={{ background: 'none', border: 'none', color: '#888', fontSize: '18px', fontWeight: 'bold', cursor: 'pointer', marginBottom: '30px', display: 'flex', alignItems: 'center', gap: '5px' }}>
        <X size={20} /> Geri Dön
      </button>
      
      <div style={{ display: 'flex', alignItems: 'center', gap: '30px', marginBottom: '50px' }}>
        <div style={{ fontSize: '80px', color: selectedApplet.color }}>{selectedApplet.icon}</div>
        <div>
          <h2 style={{ fontSize: '38px', fontWeight: '900', margin: '0', lineHeight: '1.2' }}>{selectedApplet.title}</h2>
          <p style={{ color: '#888', margin: '10px 0 0 0', fontWeight: 'bold', fontSize: '18px' }}>{selectedApplet.users} kişi kullanıyor</p>
        </div>
      </div>
      
      <div style={{ backgroundColor: '#f9fafb', padding: '30px', borderRadius: '25px', marginBottom: '30px' }}>
        <h3 style={{ fontSize: '22px', fontWeight: '800', marginBottom: '20px' }}>Kurulum Ayarları</h3>
        
        {selectedApplet.cat === "İş araçları" ? (
          renderBusinessSetup()
        ) : selectedApplet.cat === "Kişiler" ? (
          renderContactsSetup()
        ) : selectedApplet.title.includes("Hava durumunu") ? (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
            <div>
  <label
    style={{
      fontWeight: "bold",
      display: "block",
      marginBottom: "8px",
      color: "#555"
    }}
  >
    Hangi Şehir? 🏙️
  </label>

  <div style={{ position: "relative" }}>
    <select
      id="citySelect"
      defaultValue="Adana"
      style={{
        ...businessInputStyle,
        height: "56px",
        padding: "0 48px 0 18px",
        borderRadius: "16px",
        border: "2px solid #e2e8f0",
        backgroundColor: "#fff",
        color: "#1e293b",
        fontSize: "16px",
        fontWeight: "700",
        boxShadow: "0 10px 25px rgba(15, 23, 42, 0.08)",
        outline: "none",
        cursor: "pointer",
        appearance: "none",
        WebkitAppearance: "none",
        MozAppearance: "none"
      }}
    >
      {[
  "Adana",
  "Adıyaman",
  "Afyonkarahisar",
  "Ağrı",
  "Amasya",
  "Ankara",
  "Antalya",
  "Artvin",
  "Aydın",
  "Balıkesir",
  "Bilecik",
  "Bingöl",
  "Bitlis",
  "Bolu",
  "Burdur",
  "Bursa",
  "Çanakkale",
  "Çankırı",
  "Çorum",
  "Denizli",
  "Diyarbakır",
  "Edirne",
  "Elazığ",
  "Erzincan",
  "Erzurum",
  "Eskişehir",
  "Gaziantep",
  "Giresun",
  "Gümüşhane",
  "Hakkari",
  "Hatay",
  "Isparta",
  "Mersin",
  "İstanbul",
  "İzmir",
  "Kars",
  "Kastamonu",
  "Kayseri",
  "Kırklareli",
  "Kırşehir",
  "Kocaeli",
  "Konya",
  "Kütahya",
  "Malatya",
  "Manisa",
  "Kahramanmaraş",
  "Mardin",
  "Muğla",
  "Muş",
  "Nevşehir",
  "Niğde",
  "Ordu",
  "Rize",
  "Sakarya",
  "Samsun",
  "Siirt",
  "Sinop",
  "Sivas",
  "Tekirdağ",
  "Tokat",
  "Trabzon",
  "Tunceli",
  "Şanlıurfa",
  "Uşak",
  "Van",
  "Yozgat",
  "Zonguldak",
  "Aksaray",
  "Bayburt",
  "Karaman",
  "Kırıkkale",
  "Batman",
  "Şırnak",
  "Bartın",
  "Ardahan",
  "Iğdır",
  "Yalova",
  "Karabük",
  "Kilis",
  "Osmaniye",
  "Düzce"
].map((il) => (
  <option key={il} value={il}>
    {il}
  </option>
))}
    </select>

    <span
      style={{
        position: "absolute",
        right: "18px",
        top: "50%",
        transform: "translateY(-50%)",
        pointerEvents: "none",
        color: "#2563eb",
        fontSize: "18px",
        fontWeight: "900"
      }}
    >
      ▼
    </span>
  </div>
</div>
            <div><label style={{ fontWeight: 'bold', display: 'block', marginBottom: '8px', color: '#555' }}>Saat Kaçta? ⏰</label><input type="time" id="timeSelect" style={businessInputStyle} /></div>
          </div>
        ) : selectedApplet.title.includes("e-postaları") ? (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
            <div style={{ backgroundColor: '#fff3cd', padding: '15px', borderRadius: '15px', border: '1px solid #ffeeba' }}><p style={{ margin: 0, color: '#856404', fontSize: '14px', lineHeight: '1.5' }}>🔒 <b>Güvenlik Notu:</b> Kendi Gmail şifrenizi değil, Google hesabınızdan alacağınız 16 haneli <b>"Uygulama Şifresi"ni</b> girmelisiniz.</p></div>
            <div><label style={{ fontWeight: 'bold', display: 'block', marginBottom: '8px', color: '#555' }}>Senin Gmail Adresin ✉️</label><input type="email" id="myEmail" style={businessInputStyle} /></div>
            <div><label style={{ fontWeight: 'bold', display: 'block', marginBottom: '8px', color: '#555' }}>Uygulama Şifren 🔑</label><input type="password" id="myPassword" style={businessInputStyle} /></div>
            <div><label style={{ fontWeight: 'bold', display: 'block', marginBottom: '8px', color: '#555' }}>Hangi Göndericiyi Takip Edelim? 🎯</label><input type="text" id="emailSender" style={businessInputStyle} /></div>
            <div><label style={{ fontWeight: 'bold', display: 'block', marginBottom: '8px', color: '#555' }}>Özeti Nereden İletelim? 📲</label><select id="notifyChannel" style={businessInputStyle}><option value="telegram">Telegram (Ücretsiz & Anında) 🚀</option><option value="email">Kendi E-Postama Yolla 📧</option></select></div>
          </div>
        ) : selectedApplet.title.includes("Kripto/Borsa düştüğünde") ? (
          <div><div style={{ backgroundColor: '#e8f4fd', padding: '20px', borderRadius: '15px', border: '1px solid #b6d4fe' }}><h4 style={{ margin: '0 0 10px 0', color: '#004085', fontSize: '18px' }}>🤖 Aktif Piyasa Danışmanı</h4><p style={{ color: '#0056b3', fontSize: '14px', margin: '0', lineHeight: '1.5' }}>Bu otomasyon <b>Bitcoin, Dolar ve Euro</b> kurlarını takip eder.</p></div></div>
        ) : selectedApplet.title.includes("İngilizce bültenleri") ? (
          <div>
  <label
    style={{
      fontWeight: "bold",
      display: "block",
      marginBottom: "8px",
      color: "#555"
    }}
  >
    Bülten / Makale Linki 🔗
  </label>

  <input
    type="text"
    id="urlSelect"
    placeholder="https://example.com/makale-linki"
    style={{
      ...businessInputStyle,
      height: "60px",
      borderRadius: "18px",
      border: "2px solid #d1d5db",
      backgroundColor: "#ffffff",
      color: "#111827",
      WebkitTextFillColor: "#111827",
      caretColor: "#2563eb",
      boxShadow: "0 10px 25px rgba(15, 23, 42, 0.08)"
    }}
  />
</div>
        ) : selectedApplet.title.includes("Toplantı notlarını") ? (
          <div><label style={{ fontWeight: 'bold', display: 'block', marginBottom: '8px', color: '#555' }}>Toplantı Notlarını Yapıştırın 📝</label><textarea id="meetingNotes" style={businessTextareaStyle} /></div>
        ) : selectedApplet.title.includes("Blog yazılarından") ? (
  <div>
    <label
      style={{
        fontWeight: "bold",
        display: "block",
        marginBottom: "8px",
        color: "#555"
      }}
    >
      Blog / Haber / RSS Linki 💼
    </label>

    <input
      type="text"
      id="linkedinUrl"
      placeholder="Örn: https://www.bbc.com/future veya blog/RSS linki"
      style={{
        ...businessInputStyle,
        backgroundColor: "#ffffff",
        color: "#111827",
        WebkitTextFillColor: "#111827",
        caretColor: "#2563eb"
      }}
    />

    <div
      style={{
        marginTop: "18px",
        padding: "20px",
        borderRadius: "18px",
        backgroundColor: "#eafaf3",
        border: "2px solid #bbf7d0",
        color: "#065f46",
        fontSize: "17px",
        fontWeight: "700",
        lineHeight: "1.6"
      }}
    >
      🔁 <b>Arka Plan Takibi Aktif</b>
      <br />
      Bu otomasyon, girdiğiniz blog / web sitesi / RSS linkini arka planda takip eder.
      Yeni içerik bulunduğunda ChatGPT ile otomatik LinkedIn gönderi taslağı oluşturur
      ve sonucu Telegram üzerinden gönderir.
    </div>
  </div>
) : 
          (
            selectedApplet.title.includes("Başka bir sisteme webhook request") ||
            selectedApplet.title.includes("webhook request gönderme")
          ) ? (
            <div style={{ display: "flex", flexDirection: "column", gap: "18px" }}>
              <div style={{
                background: "linear-gradient(135deg, #f0fdf4, #f8fffb)",
                border: "2px solid #86efac",
                borderRadius: "20px",
                padding: "22px",
                color: "#14532d",
                lineHeight: "1.6"
              }}>
                <h4 style={{ margin: "0 0 10px 0", fontSize: "21px", fontWeight: "900" }}>
                  ⚡ Ne işe yarar?
                </h4>
                <p style={{ margin: 0, fontSize: "16px", fontWeight: "600" }}>
                  Bu özellik Mini IFTTT'nin başka bir sisteme JSON formatında webhook request göndermesini sağlar.
                  Örneğin webhook.site, başka bir backend, test API'si veya harici otomasyon sistemi bu isteği alabilir.
                </p>
              </div>

              <label style={{ fontWeight: "bold", color: "#555" }}>
                Hedef Webhook URL
              </label>
              <input
                id="outgoingWebhookUrl"
                placeholder="Örn: https://webhook.site/..."
                style={businessInputStyle}
              />

              <label style={{ fontWeight: "bold", color: "#555" }}>
                Gönderilecek Mesaj
              </label>
              <textarea
                id="outgoingWebhookMessage"
                placeholder="Mini IFTTT dış sisteme webhook gönderdi."
                defaultValue="Mini IFTTT dış sisteme webhook gönderdi."
                style={businessTextareaStyle}
              />

              <label style={{ fontWeight: "bold", color: "#555" }}>
                Durum
              </label>
              <select id="outgoingWebhookStatus" style={businessInputStyle} defaultValue="success">
                <option value="success">success</option>
                <option value="test">test</option>
                <option value="received">received</option>
              </select>

              <div style={{
                backgroundColor: "#ffffff",
                border: "1px dashed #22c55e",
                borderRadius: "16px",
                padding: "16px",
                color: "#0f172a",
                lineHeight: "1.6"
              }}>
                <strong>Test önerisi:</strong> webhook.site adresine gir, sana verilen URL'yi buraya yapıştır.
                Aktifleştirince gönderilen JSON'u webhook.site ekranında görebilirsin.
              </div>
            </div>
          ) : (
  renderDeveloperSetupInfo()
)}
        
      </div>

      <button 
        onClick={handleActivation} 
        style={{ backgroundColor: selectedApplet.color, color: selectedApplet.color === '#f3f3f3' ? '#000' : '#fff', width: '100%', padding: '20px', borderRadius: '20px', fontSize: '22px', fontWeight: '900', border: 'none', cursor: 'pointer', boxShadow: `0 10px 20px ${selectedApplet.color}40`, transition: 'transform 0.1s' }}
      >
        BAĞLANTIYI AKTİFLEŞTİR 🚀
      </button>
    </div>
  );
}
