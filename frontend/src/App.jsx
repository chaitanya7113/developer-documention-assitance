
import { useState, useEffect } from "react";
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


    const interval = setInterval(checkBackendStatus, 30000);

    // 3. Component unmount / band hone par memory clean karega
    return () => clearInterval(interval);
  }, []); // Check every 30 seconds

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

      const responseText = await response.text();

      let data = {};

      try {
        data = responseText ? JSON.parse(responseText) : {};
      } catch {
        throw new Error("Server returned an invalid response.");
      }

      if (!response.ok) {

        if ([502, 503, 504].includes(response.status)) {
          throw new Error("BACKEND_UNAVAILABLE");
        }

        throw new Error(data.error || `Request failed (${response.status}).`);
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
      if (err instanceof TypeError) {
        setError({
          title: "Connection Problem",
          message: "Unable to reach the server.",
          hint: "Check your internet connection or make sure the backend server is running.",
        });
      } else if (err.message === "BACKEND_UNAVAILABLE") {
    setError({
      title: "Backend Unavailable",
      message: "Our backend server is currently unavailable.",
      hint: "Please make sure the Django server is running and try again.",
    });
  } else {
        setError({
          title: "Request Failed",
          message: err.message || "An unexpected error occurred.",
          hint: "Please try again.",
        });
      }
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
        <div
          className="mx-4 mb-3 rounded-xl border border-red-500/30 bg-red-500/10 p-4 sm:mx-auto sm:w-full sm:max-w-3xl"
          role="alert"
        >
          <div className="flex items-start gap-3">
            <span className="text-xl text-red-400">⚠</span>

            <div>
              <h3 className="text-sm font-semibold text-red-400">
                {error.title}
              </h3>

              <p className="mt-1 text-sm text-red-300">
                {error.message}
              </p>

              <p className="mt-1 text-xs text-gray-400">
                {error.hint}
              </p>
            </div>
          </div>
        </div>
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
