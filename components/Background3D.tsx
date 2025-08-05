"use client";

import { motion } from "motion/react";
import { useEffect, useState } from "react";

export function Background3D() {
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  if (!mounted) return null;

  const shapes = Array.from({ length: 8 }, (_, i) => ({
    id: i,
    size: Math.random() * 60 + 20,
    initialX: Math.random() * window.innerWidth,
    initialY: Math.random() * window.innerHeight,
    duration: Math.random() * 10 + 15,
    delay: Math.random() * 5,
  }));

  return (
    <div className="fixed inset-0 pointer-events-none overflow-hidden -z-10">
      {/* Gradient overlay */}
      <div className="absolute inset-0 bg-gradient-to-br from-background via-background/95 to-background/90" />
      
      {/* Floating geometric shapes */}
      {shapes.map((shape) => (
        <motion.div
          key={shape.id}
          className="absolute opacity-10"
          initial={{
            x: shape.initialX,
            y: shape.initialY,
            rotateX: 0,
            rotateY: 0,
            rotateZ: 0,
          }}
          animate={{
            x: [shape.initialX, shape.initialX + 200, shape.initialX - 100, shape.initialX],
            y: [shape.initialY, shape.initialY - 150, shape.initialY + 100, shape.initialY],
            rotateX: [0, 180, 360],
            rotateY: [0, 180, 360],
            rotateZ: [0, 90, 180],
          }}
          transition={{
            duration: shape.duration,
            repeat: Infinity,
            ease: "easeInOut",
            delay: shape.delay,
          }}
          style={{
            perspective: "1000px",
            transformStyle: "preserve-3d",
          }}
        >
          {shape.id % 3 === 0 ? (
            // Golden cube
            <div
              className="bg-gradient-to-br from-primary to-accent border border-primary/30"
              style={{
                width: shape.size,
                height: shape.size,
                transform: "rotateX(45deg) rotateY(45deg)",
              }}
            />
          ) : shape.id % 3 === 1 ? (
            // Gray sphere
            <div
              className="bg-gradient-radial from-muted to-muted-foreground/20 rounded-full border border-muted-foreground/20"
              style={{
                width: shape.size,
                height: shape.size,
              }}
            />
          ) : (
            // Golden triangle
            <div
              className="bg-gradient-to-br from-accent to-primary border-l-2 border-primary/40"
              style={{
                width: 0,
                height: 0,
                borderLeft: `${shape.size}px solid transparent`,
                borderRight: `${shape.size}px solid transparent`,
                borderBottom: `${shape.size}px solid currentColor`,
                color: "var(--color-primary)",
              }}
            />
          )}
        </motion.div>
      ))}

      {/* Animated grid lines */}
      <div className="absolute inset-0 opacity-5">
        <div className="grid grid-cols-12 h-full">
          {Array.from({ length: 12 }).map((_, i) => (
            <motion.div
              key={i}
              className="border-r border-primary/20"
              initial={{ opacity: 0 }}
              animate={{ opacity: [0.1, 0.3, 0.1] }}
              transition={{
                duration: 4,
                repeat: Infinity,
                delay: i * 0.2,
              }}
            />
          ))}
        </div>
      </div>
    </div>
  );
}