import { formatINR, formatINRShort } from "@/lib/format";

describe("formatINRShort", () => {
  it("formats lakhs", () => {
    expect(formatINRShort(1_500_000)).toBe("₹15.00 L");
  });

  it("formats crores", () => {
    expect(formatINRShort(2_50_00_000)).toBe("₹2.50 Cr");
  });

  it("formats sub-lakh amounts with grouping", () => {
    expect(formatINRShort(45_000)).toBe("₹45,000");
  });
});

describe("formatINR", () => {
  it("uses the Indian currency format with no decimals", () => {
    // ₹ is the rupee sign; grouping is the Indian system (12,34,567).
    expect(formatINR(1_234_567)).toContain("12,34,567");
  });
});
