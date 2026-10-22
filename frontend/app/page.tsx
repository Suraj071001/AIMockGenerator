"use client";

import { useState } from "react";
import type { ChangeEvent, FormEvent } from "react";
import { useRouter } from "next/navigation";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { apiFetch } from "./service/api";
import { MockQAOutput } from "./service/schema";

const BACKEND_URL =
  process.env.NEXT_PUBLIC_BACKEND_URL || "http://localhost:5501";

export default function Home() {
  const router = useRouter();
  const [topic, setTopic] = useState("");
  const [questionCount, setQuestionCount] = useState(5);
  const [isLoading, setIsLoading] = useState(false);

  const handleQuestionCountChange = (event: ChangeEvent<HTMLInputElement>) => {
    const value = Number(event.target.value);

    if (Number.isNaN(value)) {
      setQuestionCount(1);
      return;
    }

    setQuestionCount(Math.min(20, Math.max(1, value)));
  };

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setIsLoading(true);

    try {
      const result = await apiFetch<MockQAOutput>(`${BACKEND_URL}/questions`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          query: topic,
          nQuestions: questionCount,
        }),
      });

      sessionStorage.setItem("mock-questions", JSON.stringify(result));
      router.push("/mock");
    } catch (error) {
      console.error("Error fetching mock questions:", error);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <main className="relative mx-auto flex min-h-screen w-full max-w-6xl items-center justify-center px-4 py-10 md:px-6">
      <section className="w-full max-w-2xl rounded-3xl border border-white/10 bg-card/70 p-6 shadow-2xl shadow-black/20 backdrop-blur-xl md:p-8">
        <div className="mb-6 space-y-2">
          <p className="inline-flex rounded-full border border-primary/35 bg-primary/15 px-3 py-1 text-xs tracking-[0.16em] uppercase text-primary">
            Smart Practice
          </p>
          <h1 className="text-4xl font-semibold tracking-tight text-balance md:text-5xl">
            AI Mock Generator
          </h1>
          <p className="max-w-xl text-sm text-muted-foreground md:text-base">
            Enter a topic and get a polished MCQ mock set instantly.
          </p>
        </div>

        <form className="space-y-6" onSubmit={handleSubmit}>
          <div className="space-y-2">
            <label className="block text-sm font-medium" htmlFor="mock-topic">
              Topic or prompt
            </label>
            <Textarea
              id="mock-topic"
              className="min-h-[170px] rounded-2xl border-white/15 bg-background/40 px-4 py-3 text-base placeholder:text-muted-foreground/90"
              placeholder="Example: Generate advanced React + TypeScript interview questions."
              value={topic}
              onChange={(event) => setTopic(event.target.value)}
              disabled={isLoading}
              required
            />
          </div>

          <div className="space-y-2">
            <label
              className="block text-sm font-medium"
              htmlFor="question-count"
            >
              Number of questions (1-15)
            </label>
            <Input
              id="question-count"
              className="h-12 rounded-2xl border-white/15 bg-background/40 px-4 text-base"
              type="number"
              min={1}
              max={15}
              value={questionCount}
              onChange={handleQuestionCountChange}
              disabled={isLoading}
              required
            />
          </div>

          <Button
            className="h-12 w-full rounded-2xl bg-primary text-base font-semibold text-primary-foreground transition hover:bg-primary/90"
            type="submit"
            disabled={isLoading}
          >
            {isLoading ? "Generating Questions..." : "Generate Mock"}
          </Button>
        </form>
      </section>
    </main>
  );
}
