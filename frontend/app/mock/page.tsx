"use client";

import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { useRouter } from "next/navigation";

import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import type { MockQAOutput } from "../service/schema";

export default function MockPage() {
  const router = useRouter();
  const [selectedAnswers, setSelectedAnswers] = useState<
    Record<number, number>
  >({});
  const [score, setScore] = useState<number | null>(null);
  const [data] = useState<MockQAOutput | null>(() => {
    if (typeof window === "undefined") {
      return null;
    }

    const rawData = sessionStorage.getItem("mock-questions");

    if (!rawData) {
      return null;
    }

    try {
      const parsedData = JSON.parse(rawData) as MockQAOutput;
      if (!parsedData.questions || parsedData.questions.length === 0) {
        return null;
      }
      return parsedData;
    } catch {
      return null;
    }
  });

  useEffect(() => {
    if (!data) {
      router.replace("/");
    }
  }, [data, router]);

  if (!data) {
    return (
      <main className="mx-auto flex min-h-screen w-full max-w-4xl items-center justify-center px-4 py-10">
        <p className="text-sm text-muted-foreground">Loading questions...</p>
      </main>
    );
  }

  const answerableQuestionIndexes = data.questions
    .map((question, index) =>
      question.options && question.options.length > 0 ? index : -1,
    )
    .filter((index) => index !== -1);

  const totalQuestions = answerableQuestionIndexes.length;
  const answeredQuestions = answerableQuestionIndexes.filter(
    (index) => selectedAnswers[index] !== undefined,
  ).length;

  const handleOptionSelect = (questionIndex: number, optionIndex: number) => {
    setSelectedAnswers((prev) => ({
      ...prev,
      [questionIndex]: optionIndex + 1,
    }));
    setScore(null);
  };

  const handleSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();

    let calculatedScore = 0;
    for (const questionIndex of answerableQuestionIndexes) {
      if (
        selectedAnswers[questionIndex] ===
        data.questions[questionIndex].correctOption
      ) {
        calculatedScore += 1;
      }
    }

    setScore(calculatedScore);
  };

  const handleReset = () => {
    setSelectedAnswers({});
    setScore(null);
  };

  return (
    <main className="mx-auto min-h-screen w-full max-w-4xl px-4 py-10 md:px-6">
      <div className="space-y-8">
        <header className="rounded-3xl border border-white/10 bg-card/70 p-6 shadow-2xl shadow-black/20 backdrop-blur-xl md:p-8">
          <p className="inline-flex rounded-full border border-primary/35 bg-primary/15 px-3 py-1 text-xs tracking-[0.16em] uppercase text-primary">
            Mock Result
          </p>
          <h1 className="mt-3 text-3xl font-semibold tracking-tight md:text-4xl">
            AI Mock Generator
          </h1>
          <p className="mt-2 text-sm text-muted-foreground">
            Generated {data.questions.length} question
            {data.questions.length > 1 ? "s" : ""}
          </p>
        </header>

        <form
          className="space-y-6 rounded-3xl border border-white/10 bg-card/70 p-5 shadow-2xl shadow-black/20 backdrop-blur-xl md:p-8"
          onSubmit={handleSubmit}
        >
          <section className="space-y-5">
            {data.questions.map((item, index) => (
              <article
                key={`${item.question}-${index}`}
                className="rounded-2xl border border-white/10 bg-background/30 p-4 md:p-5"
              >
                <h2 className="text-base font-medium md:text-lg">
                  {index + 1}. {item.question}
                </h2>

                {item.options && item.options.length > 0 ? (
                  <ul className="mt-3 space-y-2 text-sm">
                    {item.options.map((option, optionIndex) => (
                      <li key={`${option}-${optionIndex}`}>
                        <label
                          className={cn(
                            "flex items-center gap-3 rounded-xl border border-white/10 bg-background/40 p-3 transition",
                            score === null && "cursor-pointer",
                            score !== null &&
                              selectedAnswers[index] === optionIndex + 1 &&
                              selectedAnswers[index] === item.correctOption &&
                              "border-emerald-400/70 bg-emerald-500/20",
                            score !== null &&
                              selectedAnswers[index] === optionIndex + 1 &&
                              selectedAnswers[index] !== item.correctOption &&
                              "border-rose-400/70 bg-rose-500/20",
                            score === null && "hover:border-primary/60",
                          )}
                        >
                          <input
                            type="radio"
                            name={`question-${index}`}
                            value={optionIndex + 1}
                            checked={selectedAnswers[index] === optionIndex + 1}
                            disabled={score !== null}
                            onChange={() =>
                              handleOptionSelect(index, optionIndex)
                            }
                          />
                          <span>
                            {String.fromCharCode(65 + optionIndex)}. {option}
                          </span>
                        </label>
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p className="mt-2 text-sm text-muted-foreground">
                    No options available.
                  </p>
                )}
              </article>
            ))}
          </section>

          {score !== null ? (
            <div className="rounded-2xl border border-primary/35 bg-primary/10 p-4">
              <p className="text-base font-semibold md:text-lg">
                Result: {score} / {totalQuestions}
              </p>
              <p className="mt-1 text-sm text-muted-foreground">
                No negative marking.
              </p>
            </div>
          ) : null}

          <div className="flex flex-wrap gap-3">
            {score === null && answeredQuestions === totalQuestions ? (
              <Button
                type="submit"
                className="rounded-xl bg-primary px-5 text-primary-foreground hover:bg-primary/90"
              >
                Submit
              </Button>
            ) : null}
            {score !== null ? (
              <Button
                type="button"
                className="rounded-xl bg-primary px-5 text-primary-foreground hover:bg-primary/90"
                onClick={handleReset}
              >
                Reset Answers
              </Button>
            ) : null}
            <Button
              type="button"
              variant="outline"
              className="rounded-xl border-white/20 bg-background/30 px-5 hover:bg-background/50"
              onClick={() => router.push("/")}
            >
              Create Another Mock
            </Button>
          </div>

          <p className="text-sm text-muted-foreground">
            Answered {answeredQuestions} of {totalQuestions}
          </p>
        </form>
      </div>
    </main>
  );
}
