import Link from "next/link";
import { Button } from "@/components/ui/button";
import { ArrowRight } from "lucide-react";

export function Hero() {
  return (
    <section className="mx-auto max-w-[1000px] px-6 py-24 md:py-32">
      <div className="flex flex-col items-center text-center">
        <h1 className="text-4xl font-semibold tracking-tight sm:text-5xl md:text-6xl lg:text-7xl">
          Transform PRDs into Jira tickets in seconds
        </h1>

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
      </div>
    </section>
  );
}
