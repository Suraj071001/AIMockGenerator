import express from "express";
import cors from "cors";
import { MockQAInputSchema } from "./schema/mockQA";
import { generateQuestions } from "./agent/generateQuestions";

const app = express();
app.use(cors());
app.use(express.json());

app.get("/health", (req, res) => {
  res.send("Health check passed!");
});

app.post("/questions", async (req, res) => {
  try {
    const { query, nQuestions } = MockQAInputSchema.parse(req.body);

    const result = await generateQuestions(query, !nQuestions ? 5 : nQuestions);

    res.json(result);
  } catch (error) {
    res
      .status(400)
      .json({
        error: "Failed to generate questions",
        message: error instanceof Error ? error.message : "Unknown error",
      });
  }
});

const PORT = process.env.PORT || 5501;
app.listen(PORT, () => {
  console.log(`Server is running on port ${PORT}`);
});
