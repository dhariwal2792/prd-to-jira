"use client";

import Link from "next/link";
import { Button } from "@/components/ui/button";
import { ArrowRight } from "lucide-react";
import { motion } from "framer-motion";

export function Hero() {
  const text = "Transform PRDs into Jira tickets in seconds";

  const container = {
    hidden: { opacity: 0 },
    visible: (i = 1) => ({
      opacity: 1,
      transition: { staggerChildren: 0.015, delayChildren: 0.02 * i },
    }),
  };

  const child = {
    visible: {
      opacity: 1,
      y: 0,
      transition: {
        type: "spring" as const,
        damping: 12,
        stiffness: 100,
      },
    },
    hidden: {
      opacity: 0,
      y: 20,
    },
  };

  return (
    <section className="mx-auto max-w-[1000px] px-6 py-24 md:py-32">
      <div className="flex flex-col items-center text-center">
        <motion.h1
          className="text-4xl font-semibold tracking-tight sm:text-5xl md:text-6xl lg:text-7xl"
          variants={container}
          initial="hidden"
          animate="visible"
        >
          {text.split(" ").map((word, index) => (
            <span key={index} style={{ display: "inline-block", marginRight: "0.25em" }}>
              {word.split("").map((char, charIndex) => (
                <motion.span
                  key={`${index}-${charIndex}`}
                  variants={child}
                  style={{ display: "inline-block" }}
                >
                  {char}
                </motion.span>
              ))}
            </span>
          ))}
        </motion.h1>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{
            duration: 0.5,
            delay: 0.8,
            ease: [0.21, 0.47, 0.32, 0.98] as [number, number, number, number],
          }}
          className="flex flex-col items-center"
        >
          <p className="mt-6 max-w-[700px] text-lg text-muted-foreground sm:text-xl">
            Upload your product requirements document and let AI generate structured epics and stories, ready to push to Jira.
          </p>

          <div className="mt-10 flex flex-col items-center gap-4">
            <Button asChild size="lg" className="text-base transition-all duration-200 hover:scale-[1.02]">
              <Link href="/workspace">
                Get Started <ArrowRight className="ml-2 h-4 w-4" />
              </Link>
            </Button>

            <p className="text-sm text-muted-foreground">
              No sign-up required
            </p>
          </div>
        </motion.div>
      </div>
    </section>
  );
}
