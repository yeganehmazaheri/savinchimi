import React, { useState, useEffect, useRef } from "react";
import { marked } from "marked";
import DOMPurify from "dompurify";
import "./App.css";
const API_BASE = process.env.REACT_APP_API_BASE_URL;
console.log("API_BASE:", API_BASE);

console.log("APP LOADED");
console.log("API_BASE:", process.env.REACT_APP_API_BASE_URL);

// تنظیمات marked
marked.setOptions({
  breaks: true,
  gfm: true,
  headerIds: false,
  mangle: false,
});

// Icons Components
const BotIcon = () => <span></span>;
const UserIcon = () => <span></span>;
const SendIcon = () => <span>▶</span>;
const StopIcon = () => <span>■</span>;
function App() {
  const [messages, setMessages] = useState([]);
  const [inputText, setInputText] = useState("");
  const [isProcessing, setIsProcessing] = useState(false);
  const [isTyping, setIsTyping] = useState(false);
  const [isOnline, setIsOnline] = useState(navigator.onLine);
  const [showToast, setShowToast] = useState(false);
  const [toastMessage, setToastMessage] = useState("");
  const [toastType, setToastType] = useState("error");
  const [showSuggestions, setShowSuggestions] = useState(true);
  const messagesRef = useRef(null);
  const inputRef = useRef(null);
  const abortControllerRef = useRef(null);
  useEffect(() => {
    localStorage.removeItem("savin_session_id");
  }, []);

  const suggestions = [
    "What products do you export?",
    "Tell me about your services",
    "Contact information ",
    "Comprehensive logistics capabilities",
  ];

  // تابع امن برای render کردن markdown
  const renderMarkdown = (text) => {
    const rawMarkup = marked.parse(text);
    const cleanMarkup = DOMPurify.sanitize(rawMarkup);
    return { __html: cleanMarkup };
  };

  const autoScroll = () => {
    if (messagesRef.current) {
      messagesRef.current.scrollTop = messagesRef.current.scrollHeight;
    }
  };

  const showToastNotification = (message, type = "error") => {
    setToastMessage(message);
    setToastType(type);
    setShowToast(true);
    setTimeout(() => setShowToast(false), 3000);
  };

  useEffect(() => {
    const handleOnlineStatus = () => {
      const online = navigator.onLine;
      setIsOnline(online);
      if (!online) {
        showToastNotification(
          "Connection lost. Please check your internet.",
          "error"
        );
      }
    };
    window.addEventListener("online", handleOnlineStatus);
    window.addEventListener("offline", handleOnlineStatus);
    return () => {
      window.removeEventListener("online", handleOnlineStatus);
      window.removeEventListener("offline", handleOnlineStatus);
    };
  }, []);

  useEffect(() => {
    setMessages([
      {
        id: "welcome",
        text: "Welcome! I'm the **Savin Chimie Hormoz** intelligent assistant.\n\nI'm here to help with any questions about our **products, services, exports, logistics, or company**. Feel free to ask!",
        isUser: false,
        timestamp: new Date(),
      },
    ]);
  }, []);

  useEffect(() => {
    autoScroll();
  }, [messages, isTyping]);

  const handleSendMessage = async (text) => {
    if (!text.trim() || isProcessing) return;

    if (!isOnline) {
      showToastNotification(
        "You're offline. Please check your connection.",
        "error"
      );
      return;
    }


    const userMessage = {
      id: Date.now().toString(),
      text: text.trim(),
      isUser: true,
      timestamp: new Date(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInputText("");
    setIsProcessing(true);
    setIsTyping(true);
    autoScroll();

    abortControllerRef.current = new AbortController();
    // let firstChunkReceived = false;

    try {
        const storedSessionId = localStorage.getItem("savin_session_id");

        const payload = {
            message: text.trim(),
            session_id: storedSessionId || null,
            stream: false,
        };
        const response = await fetch(`${API_BASE}/chat`, {
            method: "POST",
            credentials: "include",          // ✅ مهم‌ترین
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
            signal: abortControllerRef.current.signal,
            });


      if (!response.ok) {
        throw new Error(`Server error: ${response.status}`);
        }

        const data = await response.json();

        // session_id رو ذخیره کن
        if (data.session_id) {
        localStorage.setItem("savin_session_id", data.session_id);
        }

        // متن خروجی
        let botText = data.answer ?? data.message ?? "";

        const botMessageId = Date.now() + 1;

const botMessage = {
  id: botMessageId.toString(),
  text: "",
  isUser: false,
  timestamp: new Date(),
};

setMessages((prev) => [...prev, botMessage]);

setIsTyping(false);

let displayedText = "";
let index = 0;
const fullText = botText;

const typeInterval = setInterval(() => {
  if (index < fullText.length) {
    displayedText += fullText[index];
    setMessages((prev) =>
      prev.map((msg) =>
        msg.id === botMessageId.toString()
          ? { ...msg, text: displayedText }
          : msg
      )
    );
    index++;
  } else {
    clearInterval(typeInterval);
  }
}, 20);
      const typingInterval = setInterval(() => {
        if (index < fullText.length) {
          displayedText += fullText.charAt(index);
          setMessages((prev) =>
            prev.map((msg) =>
              msg.id === botMessageId.toString()
                ? { ...msg, text: displayedText }
                : msg
            )
          );
          autoScroll();
          index++;
        } else {
          clearInterval(typingInterval);
          // اختیاری: اضافه کردن cursor blinking تا لحظه آخر
        }
      }, 30); // سرعت تایپ: 30ms بین هر حرف (کمتر = سریع‌تر، مثلاً 20)
    } catch (error) {
      if (error.name !== "AbortError") {
        showToastNotification("Connection error. Please try again.", "error");
        setMessages((prev) => prev.slice(0, -1)); // حذف پیام بات خالی
      }
      setIsTyping(false); // ← این خط رو اضافه کن (حتماً!)
    } finally {
      setIsProcessing(false);
      setIsTyping(false); // ← اینم اضافه کن (برای اطمینان دوبل)
      inputRef.current?.focus();
    }
  };

  const handleCancel = () => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
    }
    setIsProcessing(false);
    setIsTyping(false); // ← این خوبه، نگه دار
  };

  const handleSuggestionClick = (suggestion) => {
    setInputText(suggestion);
    handleSendMessage(suggestion);
  };

  return (
    <>
      <div className="loading-screen">
        <div className="loading-logo">🤖</div>
        <div className="loading-title">Savin Chimie Hormoz</div>
        <div className="loading-subtitle">Powered by Zyno</div>
      </div>

      {showToast && (
        <div className={`toast ${toastType}`}>
          <div className="toast-icon">
            {toastType === "error" ? "⚠️" : "✅"}
          </div>
          <div className="toast-message">{toastMessage}</div>
        </div>
      )}

      <div className="app-container">
        <div className="header">
          <div className="header-content">
            <div className="header-logo">🤖</div>
            <div className="header-info">
              <h1>Savin Chimie Hormoz</h1>
              <p>Powered by Zyno</p>
            </div>
          </div>
          <div className="header-status">
            <div className="status-dot"></div>
            <div className="status-text">{isOnline ? "Online" : "Offline"}</div>
          </div>
        </div>

        <div className="messages-wrapper">
          <div ref={messagesRef} className="messages-container">
            {messages.map((msg) => (
              <div
                key={msg.id}
                className={`message-wrapper ${msg.isUser ? "user" : "bot"}`}
              >
                <div className={`avatar ${msg.isUser ? "user" : "bot"}`}>
                  {msg.isUser ? <UserIcon /> : <BotIcon />}
                </div>
                <div className={`message ${msg.isUser ? "user" : "bot"}`}>
                  <div dangerouslySetInnerHTML={renderMarkdown(msg.text)} />
                </div>
              </div>
            ))}

            {isTyping && (
              <div className="typing-wrapper">
                <div className="avatar bot">
                  <BotIcon />
                </div>
                <div className="typing-indicator">
                  <div className="typing-dot"></div>
                  <div className="typing-dot"></div>
                  <div className="typing-dot"></div>
                </div>
              </div>
            )}
          </div>

          {showSuggestions && (
            <div className="suggestions">
              {suggestions.map((suggestion, idx) => (
                <button
                  key={idx}
                  className="suggestion-chip"
                  onClick={() => handleSuggestionClick(suggestion)}
                >
                  {suggestion}
                </button>
              ))}
            </div>
          )}
        </div>

        <div className="footer">
          <div className="input-wrapper">
            <input
              ref={inputRef}
              type="text"
              className="input-field"
              placeholder="Ask me anything about Savin Chimie Hormoz..."
              value={inputText}
              onChange={(e) => setInputText(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter" && !e.shiftKey && !isProcessing) {
                  e.preventDefault();
                  handleSendMessage(inputText);
                }
              }}
              disabled={isProcessing}
            />
            <button
              className={`input-button ${
                isProcessing ? "cancel-button" : "send-button"
              }`}
              onClick={() => {
                if (isProcessing) {
                  handleCancel();
                } else {
                  handleSendMessage(inputText);
                }
              }}
            >
              {isProcessing ? <StopIcon /> : <SendIcon />}
            </button>
          </div>
        </div>
      </div>
    </>
  );
}

export default App;
