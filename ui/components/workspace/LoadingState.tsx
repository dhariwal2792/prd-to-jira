"use client";

import { motion, AnimatePresence } from "framer-motion"
import { useState, useEffect } from "react"

export function LoadingState() {
  const messages = [
    "ABSORBING CONTEXT",
    "WEAVING CONNECTIONS",
    "CRYSTALLIZING PATTERNS",
    "BUILDING STRUCTURE"
  ]

  const [currentIndex, setCurrentIndex] = useState(0)

  useEffect(() => {
    const interval = setInterval(() => {
      setCurrentIndex((prev) => (prev + 1) % messages.length)
    }, 3000) // Change every 3 seconds (matches cube animation)

    return () => clearInterval(interval)
  }, [messages.length])

  return (
    <div className="w-full min-h-screen flex flex-col items-center justify-center pt-20">
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{
          duration: 0.5,
          ease: [0.21, 0.47, 0.32, 0.98] as [number, number, number, number],
        }}
        className="container"
      >
        <div className="cube">
          <div className="sides">
            <div className="top"></div>
            <div className="right"></div>
            <div className="bottom"></div>
            <div className="left"></div>
            <div className="front"></div>
            <div className="back"></div>
          </div>
        </div>
        <div className="text-container" style={{ marginTop: '200px' }}>
          <AnimatePresence mode="wait">
            <motion.div
              key={currentIndex}
              className="text"
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              transition={{ duration: 0.5 }}
              style={{
                fontSize: '1.5rem',
                color: 'hsl(var(--primary))',
                fontWeight: 600,
                letterSpacing: '0.1em'
              }}
            >
              {messages[currentIndex]}
              <span className="dot" style={{ marginLeft: '0.3em' }}>.</span>
              <span className="dot" style={{ marginLeft: '0.15em' }}>.</span>
              <span className="dot" style={{ marginLeft: '0.15em' }}>.</span>
            </motion.div>
          </AnimatePresence>
        </div>
      </motion.div>

      <style jsx>{`
        .container {
          display: flex;
          justify-content: center;
          align-items: center;
          flex-direction: column;
          margin: 0 auto;
          width: 100%;
          position: relative;
        }

        .cube {
          position: relative;
          width: 151px;
          height: 151px;
          margin: 0 auto;
        }

        .cube * {
          position: absolute;
          width: 151px;
          height: 151px;
        }

        .sides {
          animation: rotate 3s ease infinite;
          animation-delay: 0.8s;
          transform-style: preserve-3d;
          transform: rotateX(-37.5deg) rotateY(45deg);
        }

        .cube .sides * {
          box-sizing: border-box;
          background-color: hsl(var(--primary) / 0.3);
          border: 5px solid hsl(var(--primary));
        }

        .top {
          animation: top-animation 3s ease infinite;
          animation-delay: 0ms;
          transform: rotateX(90deg) translateZ(150px);
          animation-fill-mode: forwards;
          transform-origin: 50% 50%;
        }

        .bottom {
          animation: bottom-animation 3s ease infinite;
          animation-delay: 0ms;
          transform: rotateX(-90deg) translateZ(150px);
          animation-fill-mode: forwards;
          transform-origin: 50% 50%;
        }

        .front {
          animation: front-animation 3s ease infinite;
          animation-delay: 100ms;
          transform: rotateY(0deg) translateZ(150px);
          animation-fill-mode: forwards;
          transform-origin: 50% 50%;
        }

        .back {
          animation: back-animation 3s ease infinite;
          animation-delay: 100ms;
          transform: rotateY(-180deg) translateZ(150px);
          animation-fill-mode: forwards;
          transform-origin: 50% 50%;
        }

        .left {
          animation: left-animation 3s ease infinite;
          animation-delay: 100ms;
          transform: rotateY(-90deg) translateZ(150px);
          animation-fill-mode: forwards;
          transform-origin: 50% 50%;
        }

        .right {
          animation: right-animation 3s ease infinite;
          animation-delay: 100ms;
          transform: rotateY(90deg) translateZ(150px);
          animation-fill-mode: forwards;
          transform-origin: 50% 50%;
        }

        @keyframes rotate {
          0% {
            transform: rotateX(-37.5deg) rotateY(45deg);
          }
          50% {
            transform: rotateX(-37.5deg) rotateY(405deg);
          }
          100% {
            transform: rotateX(-37.5deg) rotateY(405deg);
          }
        }

        @keyframes top-animation {
          0% {
            opacity: 1;
            transform: rotateX(90deg) translateZ(150px);
          }
          20% {
            opacity: 1;
            transform: rotateX(90deg) translateZ(75px);
          }
          70% {
            opacity: 1;
            transform: rotateX(90deg) translateZ(75px);
          }
          90% {
            opacity: 1;
            transform: rotateX(90deg) translateZ(150px);
          }
          100% {
            opacity: 1;
            transform: rotateX(90deg) translateZ(150px);
          }
        }

        @keyframes bottom-animation {
          0% {
            opacity: 1;
            transform: rotateX(-90deg) translateZ(150px);
          }
          20% {
            opacity: 1;
            transform: rotateX(-90deg) translateZ(75px);
          }
          70% {
            opacity: 1;
            transform: rotateX(-90deg) translateZ(75px);
          }
          90% {
            opacity: 1;
            transform: rotateX(-90deg) translateZ(150px);
          }
          100% {
            opacity: 1;
            transform: rotateX(-90deg) translateZ(150px);
          }
        }

        @keyframes front-animation {
          0% {
            opacity: 1;
            transform: rotateY(0deg) translateZ(150px);
          }
          20% {
            opacity: 1;
            transform: rotateY(0deg) translateZ(75px);
          }
          70% {
            opacity: 1;
            transform: rotateY(0deg) translateZ(75px);
          }
          90% {
            opacity: 1;
            transform: rotateY(0deg) translateZ(150px);
          }
          100% {
            opacity: 1;
            transform: rotateY(0deg) translateZ(150px);
          }
        }

        @keyframes back-animation {
          0% {
            opacity: 1;
            transform: rotateY(-180deg) translateZ(150px);
          }
          20% {
            opacity: 1;
            transform: rotateY(-180deg) translateZ(75px);
          }
          70% {
            opacity: 1;
            transform: rotateY(-180deg) translateZ(75px);
          }
          90% {
            opacity: 1;
            transform: rotateY(-180deg) translateZ(150px);
          }
          100% {
            opacity: 1;
            transform: rotateY(-180deg) translateZ(150px);
          }
        }

        @keyframes left-animation {
          0% {
            opacity: 1;
            transform: rotateY(-90deg) translateZ(150px);
          }
          20% {
            opacity: 1;
            transform: rotateY(-90deg) translateZ(75px);
          }
          70% {
            opacity: 1;
            transform: rotateY(-90deg) translateZ(75px);
          }
          90% {
            opacity: 1;
            transform: rotateY(-90deg) translateZ(150px);
          }
          100% {
            opacity: 1;
            transform: rotateY(-90deg) translateZ(150px);
          }
        }

        @keyframes right-animation {
          0% {
            opacity: 1;
            transform: rotateY(90deg) translateZ(150px);
          }
          20% {
            opacity: 1;
            transform: rotateY(90deg) translateZ(75px);
          }
          70% {
            opacity: 1;
            transform: rotateY(90deg) translateZ(75px);
          }
          90% {
            opacity: 1;
            transform: rotateY(90deg) translateZ(150px);
          }
          100% {
            opacity: 1;
            transform: rotateY(90deg) translateZ(150px);
          }
        }

        .text-container {
          margin-top: 200px;
          width: 100%;
          min-height: 2.5rem;
          display: flex;
          justify-content: center;
          align-items: center;
        }

        .text {
          color: hsl(var(--primary));
          font-size: 1.5rem;
          font-weight: 600;
          text-align: center;
          letter-spacing: 0.1em;
        }

        .dot {
          animation: blink 1.5s infinite;
          margin-left: 0.15em;
        }

        .dot:first-of-type {
          margin-left: 0.3em;
        }

        .dot:nth-child(2) {
          animation-delay: 0.2s;
        }

        .dot:nth-child(3) {
          animation-delay: 0.4s;
        }

        .dot:nth-child(4) {
          animation-delay: 0.6s;
        }

        @keyframes blink {
          0%, 20% {
            opacity: 0.2;
          }
          50% {
            opacity: 1;
          }
          100% {
            opacity: 0.2;
          }
        }
      `}</style>
    </div>
  )
}
