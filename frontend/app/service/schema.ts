import { z } from "zod";

const Question = z.object({
  question: z
    .string()
    .describe("A generated question based on the input query"),
  options: z
    .array(z.string())
    .min(4)
    .max(4)
    .describe("The options for the generated question, if applicable")
    .optional(),
  correctOption: z.number().int().min(1).max(4),
});

export const MockQAOutputSchema = z.object({
  questions: z
    .array(Question)
    .describe("The generated questions based on the input query"),
});

export type MockQAOutput = z.infer<typeof MockQAOutputSchema>;
