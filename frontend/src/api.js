const API_BASE_URL = "http://127.0.0.1:8000";


// ==========================================
// CHAT SESSIONS
// ==========================================

export async function getChatSessions() {

  const response = await fetch(
    `${API_BASE_URL}/chat/sessions`
  );

  if (!response.ok) {

    const errorData =
      await response.json().catch(
        () => ({})
      );

    throw new Error(
      errorData.detail ||
      "Failed to load chat sessions"
    );
  }

  return response.json();
}


export async function createChatSession(
  title = "New Knowledge Chat"
) {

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

    const errorData =
      await response.json().catch(
        () => ({})
      );

    throw new Error(
      errorData.detail ||
      "Failed to create chat session"
    );
  }

  return response.json();
}


// ==========================================
// CHAT MESSAGES
// ==========================================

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

    const errorData =
      await response.json().catch(
        () => ({})
      );

    throw new Error(
      errorData.detail ||
      "Failed to send message"
    );
  }

  return response.json();
}


export async function getChatMessages(
  sessionId
) {

  const response = await fetch(
    `${API_BASE_URL}/chat-messages/${sessionId}`
  );

  if (!response.ok) {

    const errorData =
      await response.json().catch(
        () => ({})
      );

    throw new Error(
      errorData.detail ||
      "Failed to load chat messages"
    );
  }

  return response.json();
}


// ==========================================
// DOCUMENTS
// ==========================================

export async function uploadDocument(
  file
) {

  const formData =
    new FormData();

  formData.append(
    "file",
    file
  );


  const response = await fetch(
    `${API_BASE_URL}/documents/upload`,
    {
      method: "POST",
      body: formData,
    }
  );


  if (!response.ok) {

    const errorData =
      await response.json().catch(
        () => ({})
      );

    throw new Error(
      errorData.detail ||
      "Document upload failed"
    );
  }

  return response.json();
}


export async function getDocuments() {

  const response = await fetch(
    `${API_BASE_URL}/documents`
  );

  if (!response.ok) {

    const errorData =
      await response.json().catch(
        () => ({})
      );

    throw new Error(
      errorData.detail ||
      "Failed to load documents"
    );
  }

  return response.json();
}


export async function deleteDocument(
  documentId
) {

  const response = await fetch(
    `${API_BASE_URL}/documents/${documentId}`,
    {
      method: "DELETE",
    }
  );

  if (!response.ok) {

    const errorData =
      await response.json().catch(
        () => ({})
      );

    throw new Error(
      errorData.detail ||
      "Failed to delete document"
    );
  }

  return response.json();
}