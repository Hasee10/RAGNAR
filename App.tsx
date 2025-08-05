"use client";

import { Background3D } from "./components/Background3D";
import { ChatInterface } from "./components/ChatInterface";

export default function App() {
  return (
    <div className="min-h-screen relative">
      <Background3D />
      <ChatInterface />
    </div>
  );
}