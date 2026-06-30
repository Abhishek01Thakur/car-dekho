import { carSchema } from "@/lib/schemas/car";
import { recommendationItemSchema } from "@/lib/schemas/recommend";

const validCar = {
  id: "11111111-1111-1111-1111-111111111111",
  brand: "Hyundai",
  model: "Creta",
  body_type: "SUV",
  fuel: "Petrol",
  transmission: "Manual",
  safety_rating: 5,
  base_price: 1500000,
  mileage: 17.5,
  seats: 5,
  created_at: "2026-01-01T00:00:00Z",
};

describe("carSchema (contract)", () => {
  it("parses a valid car and defaults optional fields", () => {
    const car = carSchema.parse(validCar);
    expect(car.brand).toBe("Hyundai");
    expect(car.resale_value ?? null).toBeNull();
  });

  it("rejects a car missing required fields", () => {
    const { safety_rating, ...bad } = validCar;
    void safety_rating;
    expect(() => carSchema.parse(bad)).toThrow();
  });
});

describe("recommendationItemSchema (contract)", () => {
  it("defaults list fields to empty arrays", () => {
    const item = recommendationItemSchema.parse({
      car_id: "22222222-2222-2222-2222-222222222222",
      match_score: 88,
    });
    expect(item.reasons).toEqual([]);
    expect(item.alternatives).toEqual([]);
  });
});
