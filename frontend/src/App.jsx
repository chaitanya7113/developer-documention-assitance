
import { useState,useEffect, use } from "react";
import ChatHeader from "./components/ChatHeader";
import WelcomeScreen from "./components/WelcomeScreen";
import ChatInput from "./components/ChatInput";
import ChatWindow from "./components/ChatWindow";

function App() {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [live, setLive] = useState(false); // State to track if the backend is live

  useEffect(() => {
      const checkBackendStatus = async () => {
        try {
          const response = await fetch("/api/health-check/");
          if (response.ok) {
            setLive(true);
          } else {
            setLive(false);
          }
        } catch (err) {
          setLive(false);
        }
      };
      checkBackendStatus();

      // 2. Har 5 second (5000 ms) baad apne aap bar-bar chalega
    const interval = setInterval(checkBackendStatus, 30000);

    // 3. Component unmount / band hone par memory clean karega
    return () => clearInterval(interval);
    }, []); // Check every 5 seconds

  const handleSubmit = async (event) => {
    event.preventDefault();

    if (!question.trim() || loading) {
      return;
    }

    const userQuestion = question.trim();

    const userMessage = {
      id: Date.now(),
      role: "user",
      content: userQuestion,
    };

    setMessages((previousMessages) => [
      ...previousMessages,
      userMessage,
    ]);

    setQuestion("");
    setLoading(true);
    setError("");

    

    try {
      const response = await fetch("/api/chat/", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          question: userQuestion,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || "Something went wrong.");
      }

      const assistantMessage = {
        id: Date.now() + 1,
        role: "assistant",
        content: data.answer || "No answer received.",
        citations: data.citations || [],
      };

      setMessages((previousMessages) => [
        ...previousMessages,
        assistantMessage,
      ]);

    } catch (err) {
      setError(err.message || "Failed to connect to the backend.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex min-h-screen flex-col bg-gray-900">
      <ChatHeader live={live} />

      {messages.length === 0 && !loading ? (
        <WelcomeScreen />
      ) : (
        <ChatWindow
          messages={messages}
          loading={loading}
        />
      )}

      {error && (
        <p className="mx-auto mb-2 text-sm text-red-600" role="alert">
          {error}
        </p>
      )}

      <ChatInput
        question={question}
        setQuestion={setQuestion}
        handleSubmit={handleSubmit}
        loading={loading}
      />
    </div>
  );
}

export default App;
