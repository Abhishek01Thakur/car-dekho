import { render, screen } from "@testing-library/react";

import { CarCard } from "@/components/car/car-card";
import type { Car } from "@/lib/schemas/car";

const car: Car = {
  id: "11111111-1111-1111-1111-111111111111",
  brand: "Tata",
  model: "Nexon",
  body_type: "SUV",
  fuel: "Petrol",
  transmission: "Manual",
  safety_rating: 5,
  base_price: 1_200_000,
  mileage: 17.4,
  seats: 5,
  resale_value: null,
  features: null,
  dimensions: null,
  available_cities: null,
  created_at: "2026-01-01T00:00:00Z",
};

describe("CarCard", () => {
  it("renders the car name, price, and links to the detail page", () => {
    render(<CarCard car={car} />);

    expect(screen.getByText("Tata Nexon")).toBeInTheDocument();
    expect(screen.getByText("₹12.00 L")).toBeInTheDocument();
    expect(screen.getByRole("link")).toHaveAttribute("href", `/cars/${car.id}`);
  });
});
