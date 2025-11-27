"use client";

import { Upload, Edit3, Send } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import { motion } from "framer-motion";

const features = [
  {
    icon: Upload,
    title: "Upload & Parse",
    description: "Support for PDF and Word documents. Simply drag and drop your PRD.",
  },
  {
    icon: Edit3,
    title: "Review & Edit",
    description: "AI generates epics and stories. Edit inline, reorder with drag-and-drop, or add your own.",
  },
  {
    icon: Send,
    title: "Push to Jira",
    description: "One click to create all items in your Jira project.",
  },
];

export function Features() {
  const container = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: 0.15,
        delayChildren: 0.2,
      },
    },
  };

  const item = {
    hidden: { opacity: 0, y: 20 },
    visible: {
      opacity: 1,
      y: 0,
      transition: {
        duration: 0.5,
        ease: [0.21, 0.47, 0.32, 0.98] as [number, number, number, number],
      },
    },
  };

  return (
    <section className="mx-auto max-w-[1000px] px-6 pt-0 pb-16 md:pb-24">
      <motion.div
        className="grid gap-8 md:grid-cols-3"
        variants={container}
        initial="hidden"
        whileInView="visible"
        viewport={{ once: true, margin: "-100px" }}
      >
        {features.map((feature) => {
          const Icon = feature.icon;
          return (
            <motion.div key={feature.title} variants={item}>
              <Card className="border-border/40 bg-card/50 transition-all duration-200 hover:border-border hover:bg-card h-full">
              <CardContent className="flex flex-col items-start gap-4 p-6">
                <div className="rounded-lg bg-primary/10 p-3">
                  <Icon className="h-6 w-6 text-primary" />
                </div>
                <div className="space-y-2">
                  <h3 className="font-semibold">{feature.title}</h3>
                  <p className="text-sm text-muted-foreground leading-relaxed">
                    {feature.description}
                  </p>
                </div>
              </CardContent>
              </Card>
            </motion.div>
          );
        })}
      </motion.div>
    </section>
  );
}
