import { Upload, Edit3, Send } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";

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
  return (
    <section className="mx-auto max-w-[1000px] px-6 py-16 md:py-24">
      <div className="grid gap-8 md:grid-cols-3">
        {features.map((feature) => {
          const Icon = feature.icon;
          return (
            <Card
              key={feature.title}
              className="border-border/40 bg-card/50 transition-all duration-200 hover:border-border hover:bg-card"
            >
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
          );
        })}
      </div>
    </section>
  );
}
