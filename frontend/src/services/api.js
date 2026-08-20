const API_BASE_URL = "http://127.0.0.1:8000";

// ==============================
// CHAT SESSIONS
// ==============================

export async function getChatSessions() {
  const response = await fetch(
    `${API_BASE_URL}/chat/sessions`
  );

  if (!response.ok) {
    throw new Error("Failed to load chat sessions");
  }

  return response.json();
}


export async function createChatSession(title) {
  const response = await fetch(
    `${API_BASE_URL}/chat/sessions`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        title: title,
      }),
    }
  );

  if (!response.ok) {
    throw new Error("Failed to create chat session");
  }

  return response.json();
}


export async function deleteChatSession(sessionId) {
  const response = await fetch(
    `${API_BASE_URL}/chat/sessions/${sessionId}`,
    {
      method: "DELETE",
    }
  );

  if (!response.ok) {
    let errorMessage = "Failed to delete chat session";

    try {
      const errorData = await response.json();

      errorMessage =
        errorData.detail || errorMessage;
    } catch {
      // Ignore JSON parsing errors
    }

    throw new Error(errorMessage);
  }

  return response.json();
}


// ==============================
// CHAT MESSAGES
// ==============================

export async function getChatMessages(sessionId) {
  const response = await fetch(
    `${API_BASE_URL}/chat-messages/${sessionId}`
  );

  if (!response.ok) {
    let errorMessage = "Failed to load chat messages";

    try {
      const errorData = await response.json();

      errorMessage =
        errorData.detail || errorMessage;
    } catch {
      // Ignore JSON parsing errors
    }

    throw new Error(errorMessage);
  }

  return response.json();
}


export async function sendChatMessage(
  sessionId,
  question
) {
  const response = await fetch(
    `${API_BASE_URL}/chat-messages/send`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        session_id: sessionId,
        question: question,
      }),
    }
  );

  if (!response.ok) {
    let errorMessage =
      "Failed to send message";

    try {
      const errorData = await response.json();

      errorMessage =
        errorData.detail || errorMessage;
    } catch {
      // Ignore JSON parsing errors
    }

    throw new Error(errorMessage);
  }

  return response.json();
}


// ==============================
// DOCUMENTS
// ==============================

export async function uploadDocument(file) {
  const formData = new FormData();

  formData.append("file", file);

  const response = await fetch(
    `${API_BASE_URL}/documents/upload`,
    {
      method: "POST",
      body: formData,
    }
  );

  if (!response.ok) {
    let errorMessage =
      "Document upload failed";

    try {
      const errorData = await response.json();

      errorMessage =
        errorData.detail || errorMessage;
    } catch {
      // Ignore JSON parsing errors
    }

    throw new Error(errorMessage);
  }

  return response.json();
}


export async function getDocuments() {
  const response = await fetch(
    `${API_BASE_URL}/documents`
  );

  if (!response.ok) {
    throw new Error(
      "Failed to load documents"
    );
  }

  return response.json();
}


export async function deleteDocument(documentId) {
  const response = await fetch(
    `${API_BASE_URL}/documents/${documentId}`,
    {
      method: "DELETE",
    }
  );

  if (!response.ok) {
    let errorMessage =
      "Failed to delete document";

    try {
      const errorData = await response.json();

      errorMessage =
        errorData.detail || errorMessage;
    } catch {
      // Ignore JSON parsing errors
    }

    throw new Error(errorMessage);
  }

  return response.json();
}