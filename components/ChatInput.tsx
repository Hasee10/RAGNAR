"use client";

import { motion } from "motion/react";
import { Send, Mic, Paperclip } from "lucide-react";
import { Button } from "./ui/button";
import { Textarea } from "./ui/textarea";
import { useState } from "react";

interface ChatInputProps {
  onSendMessage: (message: string) => void;
  isLoading?: boolean;
}

export function ChatInput({ onSendMessage, isLoading = false }: ChatInputProps) {
  const [message, setMessage] = useState("");
  const [isFocused, setIsFocused] = useState(false);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (message.trim() && !isLoading) {
      onSendMessage(message.trim());
      setMessage("");
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  return (
    <motion.div
      initial={{ y: 100, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      transition={{ duration: 0.5, ease: "easeOut" }}
      className="relative"
    >
      {/* Glowing border effect */}
      <motion.div
        className="absolute -inset-1 bg-gradient-to-r from-primary via-accent to-primary rounded-2xl opacity-30 blur-sm"
        animate={{
          opacity: isFocused ? 0.6 : 0.3,
          scale: isFocused ? 1.02 : 1,
        }}
        transition={{ duration: 0.3 }}
      />
      
      <motion.div
        className="relative bg-card border border-border rounded-2xl shadow-2xl backdrop-blur-sm"
        style={{
          transformStyle: "preserve-3d",
        }}
        whileHover={{
          rotateX: 1,
          rotateY: 1,
          scale: 1.005,
        }}
        transition={{ duration: 0.2 }}
      >
        <form onSubmit={handleSubmit} className="flex items-end gap-3 p-4">
          {/* Attachment button */}
          <motion.div
            whileHover={{ scale: 1.1, rotateZ: 15 }}
            whileTap={{ scale: 0.9 }}
          >
            <Button
              type="button"
              variant="ghost"
              size="icon"
              className="h-10 w-10 rounded-full bg-muted/50 hover:bg-primary/10 hover:text-primary transition-all duration-300"
            >
              <Paperclip className="h-4 w-4" />
            </Button>
          </motion.div>

          {/* Text input */}
          <div className="flex-1 relative">
            <Textarea
              value={message}
              onChange={(e) => setMessage(e.target.value)}
              onKeyPress={handleKeyPress}
              onFocus={() => setIsFocused(true)}
              onBlur={() => setIsFocused(false)}
              placeholder="Type your message to the AI agent..."
              className="min-h-[52px] max-h-32 resize-none border-0 bg-transparent focus-visible:ring-0 focus-visible:ring-offset-0 pr-12"
              disabled={isLoading}
            />
            
            {/* Character count indicator */}
            <motion.div
              className="absolute bottom-2 right-2 text-xs text-muted-foreground"
              initial={{ opacity: 0 }}
              animate={{ opacity: message.length > 50 ? 1 : 0 }}
            >
              {message.length}
            </motion.div>
          </div>

          {/* Voice input button */}
          <motion.div
            whileHover={{ scale: 1.1, rotateZ: -15 }}
            whileTap={{ scale: 0.9 }}
          >
            <Button
              type="button"
              variant="ghost"
              size="icon"
              className="h-10 w-10 rounded-full bg-muted/50 hover:bg-primary/10 hover:text-primary transition-all duration-300"
            >
              <Mic className="h-4 w-4" />
            </Button>
          </motion.div>

          {/* Send button */}
          <motion.div
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            animate={{
              rotateY: isLoading ? [0, 360] : 0,
            }}
            transition={{
              rotateY: { duration: 1, repeat: isLoading ? Infinity : 0 },
            }}
          >
            <Button
              type="submit"
              disabled={!message.trim() || isLoading}
              className={`
                h-12 w-12 rounded-full bg-gradient-to-br from-primary to-accent
                hover:from-accent hover:to-primary text-primary-foreground
                shadow-lg hover:shadow-xl disabled:opacity-50 disabled:cursor-not-allowed
                transition-all duration-300 pulse-glow
                ${isLoading ? "animate-pulse" : ""}
              `}
              style={{
                transformStyle: "preserve-3d",
              }}
            >
              <Send className="h-5 w-5" />
            </Button>
          </motion.div>
        </form>
      </motion.div>
    </motion.div>
  );
}