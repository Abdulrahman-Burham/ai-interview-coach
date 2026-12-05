import { describe, it, expect, beforeEach } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import App from "@/App";

describe("AI Interview Coach Frontend", () => {
  beforeEach(() => {
    localStorage.clear();
  });

  it("renders landing page and toggles Arabic/English language", () => {
    render(<App />);
    expect(screen.getByText(/Master Every Technical & Behavioral Interview/i)).toBeInTheDocument();

    const langBtn = screen.getByRole("button", { name: /toggle language/i });
    fireEvent.click(langBtn);

    expect(document.documentElement.dir).toBe("rtl");
    expect(screen.getByText(/أتقن المقابلات التقنية والسلوكية/i)).toBeInTheDocument();
  });

  it("navigates to login and about pages", () => {
    render(<App />);
    const signInLinks = screen.getAllByText(/Sign In/i);
    fireEvent.click(signInLinks[0]);
    expect(screen.getByText(/Welcome back/i)).toBeInTheDocument();

    const aboutLinks = screen.getAllByText(/About Project/i);
    fireEvent.click(aboutLinks[0]);
    expect(screen.getByText(/Responsible AI & Ethical Limitations/i)).toBeInTheDocument();
  });

  it("toggles dark and light themes", () => {
    render(<App />);
    const themeBtn = screen.getByRole("button", { name: /toggle theme/i });
    fireEvent.click(themeBtn);
    expect(document.documentElement.classList.contains("light")).toBe(true);
    fireEvent.click(themeBtn);
    expect(document.documentElement.classList.contains("dark")).toBe(true);
  });
});
