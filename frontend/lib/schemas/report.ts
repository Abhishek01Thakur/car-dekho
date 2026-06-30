import { z } from "zod";

export const reportRecommendationSchema = z.object({
  car_id: z.string(),
  match_score: z.number(),
  reasons: z.array(z.string()).default([]),
  pros: z.array(z.string()).default([]),
  cons: z.array(z.string()).default([]),
  expected_ownership_cost: z.number().nullable().optional(),
});

/** Mirrors the `sections` assembled by report_service.assemble_report. */
export const reportSectionsSchema = z
  .object({
    buyer_profile: z
      .object({
        traits: z.array(z.string()).default([]),
        preferences: z.record(z.unknown()).default({}),
      })
      .nullable(),
    recommendations: z.array(reportRecommendationSchema).default([]),
    comparison: z
      .object({
        car_ids: z.array(z.string()).default([]),
        verdict: z.string(),
      })
      .nullable(),
    ownership_cost: z
      .object({
        five_year_total: z.number().nullable(),
        currency: z.string().default("INR"),
      })
      .nullable(),
  })
  .passthrough();
export type ReportSections = z.infer<typeof reportSectionsSchema>;

/** Mirrors backend `ReportResponse`. */
export const reportResponseSchema = z.object({
  sections: reportSectionsSchema,
  markdown: z.string().nullable().optional(),
  artifact_task_id: z.string().nullable().optional(),
});
export type ReportResponse = z.infer<typeof reportResponseSchema>;

export type ReportFormat = "json" | "md" | "pdf";
