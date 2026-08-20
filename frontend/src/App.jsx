import { useEffect, useRef, useState } from "react";

import {
  getChatSessions,
  createChatSession,
  sendChatMessage,
  getChatMessages,
  uploadDocument,
} from "./api";

import "./App.css";


function App() {

  // ==========================================
  // STATE
  // ==========================================

  const [sessions, setSessions] = useState([]);

  const [activeSessionId, setActiveSessionId] =
    useState(null);

  const [messages, setMessages] = useState([]);

  const [input, setInput] = useState("");

  const [loadingSessions, setLoadingSessions] =
    useState(true);

  const [loadingMessages, setLoadingMessages] =
    useState(false);

  const [sendingMessage, setSendingMessage] =
    useState(false);

  const [uploading, setUploading] =
    useState(false);

  const [error, setError] =
    useState("");

  const [uploadMessage, setUploadMessage] =
    useState("");

  const fileInputRef = useRef(null);

  const messagesEndRef = useRef(null);


  // ==========================================
  // LOAD CHAT SESSIONS ON STARTUP
  // ==========================================

  useEffect(() => {

    loadChatSessions();

  }, []);


  // ==========================================
  // AUTO SCROLL CHAT
  // ==========================================

  useEffect(() => {

    messagesEndRef.current?.scrollIntoView({
      behavior: "smooth",
    });

  }, [messages]);


  // ==========================================
  // LOAD CHAT SESSIONS
  // ==========================================

  const loadChatSessions = async () => {

    try {

      setLoadingSessions(true);

      const data =
        await getChatSessions();

      console.log(
        "CHAT SESSIONS:",
        data
      );

      /*
        Backend might return either:

        [
          {...}
        ]

        OR

        {
          sessions: [...]
        }
      */

      const sessionsList =
        Array.isArray(data)
          ? data
          : data.sessions || [];

      setSessions(
        sessionsList
      );


      // ----------------------------------------
      // Automatically select first session
      // ----------------------------------------

      if (
        sessionsList.length > 0 &&
        !activeSessionId
      ) {

        const firstSession =
          sessionsList[0];

        const sessionId =
          firstSession.id ||
          firstSession.session_id;

        if (sessionId) {

          setActiveSessionId(
            sessionId
          );

          await loadChatMessages(
            sessionId
          );
        }
      }

    } catch (error) {

      console.error(
        "Failed to load chat sessions:",
        error
      );

      setError(
        "Failed to load chat sessions."
      );

    } finally {

      setLoadingSessions(false);
    }
  };


  // ==========================================
  // LOAD CHAT MESSAGES
  // ==========================================

  const loadChatMessages = async (
    sessionId
  ) => {

    if (!sessionId) {
      return;
    }

    try {

      setLoadingMessages(true);

      setError("");

      const data =
        await getChatMessages(
          sessionId
        );

      console.log(
        "CHAT MESSAGES:",
        data
      );

      const messagesList =
        Array.isArray(data)
          ? data
          : data.messages || [];

      setMessages(
        messagesList
      );

    } catch (error) {

      console.error(
        "Failed to load chat messages:",
        error
      );

      setError(
        "Failed to load chat messages."
      );

      setMessages([]);

    } finally {

      setLoadingMessages(false);
    }
  };


  // ==========================================
  // SELECT CHAT SESSION
  // ==========================================

  const handleSelectSession = async (
    session
  ) => {

    const sessionId =
      session.id ||
      session.session_id;

    if (!sessionId) {
      return;
    }

    setActiveSessionId(
      sessionId
    );

    setMessages([]);

    setError("");

    await loadChatMessages(
      sessionId
    );
  };


  // ==========================================
  // CREATE NEW CHAT
  // ==========================================

  const handleNewChat = async () => {

    try {

      setError("");

      const response =
        await createChatSession(
          "New Knowledge Chat"
        );

      console.log(
        "NEW CHAT RESPONSE:",
        response
      );

      const newSession =
        response.session ||
        response;

      const newSessionId =
        newSession.id ||
        newSession.session_id;

      if (!newSessionId) {

        throw new Error(
          "Chat session ID was not returned."
        );
      }


      // Add new chat to sidebar

      setSessions(
        (previousSessions) => [

          newSession,

          ...previousSessions,
        ]
      );


      // Select new chat

      setActiveSessionId(
        newSessionId
      );


      // Clear current messages

      setMessages([]);


      // Clear input

      setInput("");

    } catch (error) {

      console.error(
        "Failed to create chat:",
        error
      );

      setError(
        "Failed to create a new chat."
      );
    }
  };


  // ==========================================
  // SEND CHAT MESSAGE
  // ==========================================

  const handleSendMessage = async () => {

    const question =
      input.trim();


    // Don't send empty message

    if (!question) {
      return;
    }


    // ------------------------------------------
    // CREATE CHAT IF NONE EXISTS
    // ------------------------------------------

    let sessionId =
      activeSessionId;

    if (!sessionId) {

      try {

        const response =
          await createChatSession(
            "New Knowledge Chat"
          );

        const newSession =
          response.session ||
          response;

        sessionId =
          newSession.id ||
          newSession.session_id;

        if (!sessionId) {

          throw new Error(
            "Chat session ID was not returned."
          );
        }

        setSessions(
          (previousSessions) => [

            newSession,

            ...previousSessions,
          ]
        );

        setActiveSessionId(
          sessionId
        );

      } catch (error) {

        console.error(
          "Failed to create chat:",
          error
        );

        setError(
          "Failed to create chat session."
        );

        return;
      }
    }


    // ------------------------------------------
    // PREPARE UI
    // ------------------------------------------

    setInput("");

    setError("");

    setSendingMessage(true);


    // ------------------------------------------
    // SHOW USER MESSAGE IMMEDIATELY
    // ------------------------------------------

    const temporaryUserMessage = {

      id:
        `temp-user-${Date.now()}`,

      role:
        "user",

      content:
        question,

      created_at:
        new Date().toISOString(),
    };


    setMessages(
      (previousMessages) => [

        ...previousMessages,

        temporaryUserMessage,
      ]
    );


    try {

      // ----------------------------------------
      // CALL BACKEND
      // ----------------------------------------

      const response =
        await sendChatMessage(
          sessionId,
          question
        );


      // IMPORTANT:
      // View exact backend response

      console.log(
        "FULL BACKEND RESPONSE:",
        response
      );


      // ----------------------------------------
      // REMOVE TEMPORARY USER MESSAGE
      // ----------------------------------------

      setMessages(
        (previousMessages) =>
          previousMessages.filter(
            (message) =>
              message.id !==
              temporaryUserMessage.id
          )
      );


      // ----------------------------------------
      // ADD REAL USER MESSAGE
      // ----------------------------------------

      const realUserMessage =
        response.user_message || {

          id:
            `user-${Date.now()}`,

          role:
            "user",

          content:
            question,

          created_at:
            new Date().toISOString(),
        };


      // ----------------------------------------
      // THIS IS THE IMPORTANT FIX
      // ----------------------------------------

      const assistantMessage =
        response.assistant_message;


      if (!assistantMessage) {

        throw new Error(
          "Backend did not return assistant_message."
        );
      }


      const formattedAssistantMessage = {

        id:
          assistantMessage.id ||
          `assistant-${Date.now()}`,

        role:
          assistantMessage.role ||
          "assistant",

        // IMPORTANT FIX
        content:
          assistantMessage.content ||
          "I could not generate an answer.",

        created_at:
          assistantMessage.created_at ||
          new Date().toISOString(),

        sources:
          response.sources || [],
      };


      // ----------------------------------------
      // UPDATE CHAT UI
      // ----------------------------------------

      setMessages(
        (previousMessages) => [

          ...previousMessages,

          realUserMessage,

          formattedAssistantMessage,
        ]
      );


      // ----------------------------------------
      // OPTIONAL: UPDATE CHAT TITLE
      // ----------------------------------------

      if (
        question.length > 0
      ) {

        setSessions(
          (previousSessions) =>
            previousSessions.map(
              (session) => {

                const currentId =
                  session.id ||
                  session.session_id;

                if (
                  currentId === sessionId
                ) {

                  return {

                    ...session,

                    title:
                      session.title ===
                        "New Knowledge Chat" ||
                      session.title ===
                        "New Chat"
                        ? question.length > 28
                          ? `${question.substring(
                              0,
                              28
                            )}...`
                          : question
                        : session.title,
                  };
                }

                return session;
              }
            )
        );
      }

    } catch (error) {

      console.error(
        "Failed to send chat message:",
        error
      );


      // Remove temporary message

      setMessages(
        (previousMessages) =>
          previousMessages.filter(
            (message) =>
              message.id !==
              temporaryUserMessage.id
          )
      );


      // Add error message

      const errorMessage = {

        id:
          `error-${Date.now()}`,

        role:
          "assistant",

        content:
          error.message ||
          "Sorry, something went wrong while processing your question.",

        created_at:
          new Date().toISOString(),
      };


      setMessages(
        (previousMessages) => [

          ...previousMessages,

          errorMessage,
        ]
      );

    } finally {

      setSendingMessage(false);
    }
  };


  // ==========================================
  // HANDLE ENTER KEY
  // ==========================================

  const handleKeyDown = (
    event
  ) => {

    if (
      event.key === "Enter" &&
      !event.shiftKey
    ) {

      event.preventDefault();

      handleSendMessage();
    }
  };


  // ==========================================
  // UPLOAD DOCUMENT
  // ==========================================

  const handleUploadClick = () => {

    fileInputRef.current?.click();
  };


  const handleFileChange = async (
    event
  ) => {

    const file =
      event.target.files?.[0];


    if (!file) {
      return;
    }


    try {

      setUploading(true);

      setUploadMessage("");

      setError("");


      const response =
        await uploadDocument(
          file
        );


      console.log(
        "UPLOAD RESPONSE:",
        response
      );


      setUploadMessage(
        `Successfully uploaded: ${file.name}`
      );

    } catch (error) {

      console.error(
        "Document upload failed:",
        error
      );

      setUploadMessage("");

      setError(
        error.message ||
        "Failed to upload document."
      );

    } finally {

      setUploading(false);


      // Reset file input

      event.target.value = "";
    }
  };


  // ==========================================
  // FORMAT CHAT TITLE
  // ==========================================

  const getSessionTitle = (
    session
  ) => {

    const title =
      session.title ||
      "New Knowledge Chat";

    if (
      title.length > 18
    ) {

      return (
        title.substring(0, 18) +
        "..."
      );
    }

    return title;
  };


  // ==========================================
  // RENDER
  // ==========================================

  return (

    <div className="app-container">


      {/* ===================================== */}
      {/* SIDEBAR */}
      {/* ===================================== */}

      <aside className="sidebar">


        {/* LOGO */}

        <div className="logo-section">

          <div className="brain-icon">
            🧠
          </div>


          <div>

            <h1 className="logo-title">
              Knowledge
              <br />
              Brain
            </h1>

            <p className="logo-subtitle">
              Enterprise AI
            </p>

          </div>

        </div>


        {/* NEW CHAT BUTTON */}

        <button
          className="new-chat-button"
          onClick={handleNewChat}
        >
          + New Chat
        </button>


        {/* RECENT CHATS */}

        <div className="recent-chats-section">

          <h3>
            RECENT CHATS
          </h3>


          <div className="sessions-list">

            {loadingSessions && (

              <p className="sidebar-status">
                Loading chats...
              </p>
            )}


            {!loadingSessions &&
              sessions.length === 0 && (

                <p className="sidebar-status">
                  No chats yet
                </p>
              )}


            {sessions.map(
              (session) => {

                const sessionId =
                  session.id ||
                  session.session_id;


                return (

                  <button
                    key={sessionId}
                    className={
                      `session-item ${
                        activeSessionId ===
                        sessionId
                          ? "active-session"
                          : ""
                      }`
                    }
                    onClick={() =>
                      handleSelectSession(
                        session
                      )
                    }
                  >

                    <span className="chat-icon">
                      💬
                    </span>


                    <span className="session-title">

                      {getSessionTitle(
                        session
                      )}

                    </span>

                  </button>
                );
              }
            )}

          </div>

        </div>


        {/* SIDEBAR BOTTOM */}

        <div className="sidebar-bottom">


          <input
            type="file"
            ref={fileInputRef}
            onChange={handleFileChange}
            style={{
              display: "none",
            }}
            accept=".pdf,.txt,.doc,.docx"
          />


          <button
            className="upload-button"
            onClick={handleUploadClick}
            disabled={uploading}
          >

            <span>
              📄
            </span>

            <span>
              {uploading
                ? "Uploading..."
                : "Upload Document"}
            </span>

          </button>


          {uploadMessage && (

            <p className="upload-success">

              {uploadMessage}

            </p>
          )}


          <div className="system-status">

            <span className="status-dot">
            </span>

            <span>
              AI System Online
            </span>

          </div>

        </div>

      </aside>


      {/* ===================================== */}
      {/* MAIN CHAT AREA */}
      {/* ===================================== */}

      <main className="main-container">


        {/* HEADER */}

        <header className="chat-header">

          <div>

            <h1>
              Enterprise Knowledge Brain
            </h1>

            <p>
              AI-powered enterprise knowledge assistant
            </p>

          </div>


          <div className="connection-status">

            <span className="connection-dot">
            </span>

            <span>
              Connected
            </span>

          </div>

        </header>


        {/* ERROR */}

        {error && (

          <div className="error-banner">

            {error}

          </div>
        )}


        {/* CHAT CONTENT */}

        <section className="messages-container">


          {/* INITIAL MESSAGE */}

          {messages.length === 0 &&
            !loadingMessages && (

              <div className="message-row assistant-row">

                <div className="avatar assistant-avatar">
                  AI
                </div>


                <div className="message-bubble assistant-message">

                  Hello! I'm ready. Ask me anything
                  about your enterprise knowledge.

                </div>

              </div>
            )}


          {/* LOADING */}

          {loadingMessages && (

            <div className="loading-chat">

              Loading chat messages...

            </div>
          )}


          {/* CHAT MESSAGES */}

          {messages.map(
            (message) => {

              const isUser =
                message.role === "user";


              return (

                <div
                  key={message.id}
                  className={
                    `message-row ${
                      isUser
                        ? "user-row"
                        : "assistant-row"
                    }`
                  }
                >

                  {!isUser && (

                    <div className="avatar assistant-avatar">
                      AI
                    </div>
                  )}


                  <div
                    className={
                      `message-bubble ${
                        isUser
                          ? "user-message"
                          : "assistant-message"
                      }`
                    }
                  >

                    <div className="message-content">

                      {message.content}

                    </div>


                    {/* SOURCES */}

                    {!isUser &&
                      message.sources &&
                      message.sources.length > 0 && (

                        <div className="sources-container">

                          <p className="sources-title">
                            Sources:
                          </p>


                          {message.sources.map(
                            (
                              source,
                              index
                            ) => (

                              <div
                                key={
                                  source.chunk_id ||
                                  index
                                }
                                className="source-item"
                              >

                                📄{" "}

                                {source.document}

                                {" — "}

                                {Math.round(
                                  source.similarity *
                                  100
                                )}

                                % match

                              </div>
                            )
                          )}

                        </div>
                      )}

                  </div>


                  {isUser && (

                    <div className="avatar user-avatar">
                      YOU
                    </div>
                  )}

                </div>
              );
            }
          )}


          {/* THINKING */}

          {sendingMessage && (

            <div className="message-row assistant-row">

              <div className="avatar assistant-avatar">
                AI
              </div>


              <div className="message-bubble assistant-message thinking-message">

                Thinking...

              </div>

            </div>
          )}


          <div
            ref={messagesEndRef}
          />

        </section>


        {/* ===================================== */}
        {/* INPUT AREA */}
        {/* ===================================== */}

        <section className="input-section">

          <div className="input-wrapper">

            <input
              type="text"
              value={input}
              onChange={(event) =>
                setInput(
                  event.target.value
                )
              }
              onKeyDown={handleKeyDown}
              placeholder="Ask about your enterprise knowledge..."
              disabled={sendingMessage}
            />


            <button
              className="send-button"
              onClick={handleSendMessage}
              disabled={
                sendingMessage ||
                !input.trim()
              }
            >

              ➤

            </button>

          </div>


          <p className="disclaimer">

            Enterprise Knowledge Brain can make mistakes.
            Verify important information.

          </p>

        </section>

      </main>

    </div>
  );
}


export default App;