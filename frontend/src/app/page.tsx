"use client";

import { useState, useEffect } from "react";
import LoginForm from "@/components/LoginForm";
import ChatWindow from "@/components/ChatWindow";
import { isAuthenticated } from "@/lib/auth";

export default function Home() {
  const [authed, setAuthed] = useState(false);
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setAuthed(isAuthenticated());
    setMounted(true);
  }, []);

  if (!mounted) return null;

  if (!authed) {
    return <LoginForm onSuccess={() => setAuthed(true)} />;
  }

  return <ChatWindow onLogout={() => setAuthed(false)} />;
}
