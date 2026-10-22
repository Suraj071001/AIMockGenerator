import { MockQAOutput, MockQAOutputSchema } from "../schema/mockQA";
import { createChatModel } from "./lc-models";

export async function generateQuestions(
  query: string,
  nQuestions: number,
): Promise<MockQAOutput> {
  const { model } = createChatModel();

  const system = `You are a assistant who can generate questions based on the given query. You will provide list of questions with options and correct answer. The questions should be based on the query and should be relevant to the topic. The questions should be clear and concise. The options should be plausible and should not be too easy or too hard. The correct answer should be one of the options.`;
  const user =
    `Generate questions based on the following query:\n` +
    query +
    `\nReturn fields : questions (array of generated questions with options and correct answer) \nNumber of questions to generate: ${nQuestions ? nQuestions : 5}`;

  const structured = model.withStructuredOutput(MockQAOutputSchema);

  const result = await structured.invoke([
    { role: "system", content: system },
    { role: "user", content: user },
  ]);

  return result;
}
