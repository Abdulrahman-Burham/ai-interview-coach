import * as React from "react";
import { cn } from "@/utils/cn";

export const Progress: React.FC<{ value: number; className?: string }> = ({
  value,
  className,
}) => {
  const clamped = Math.max(0, Math.min(100, value));
  return (
    <div
      className={cn(
        "relative h-2 w-full overflow-hidden rounded-full bg-secondary",
        className
      )}
    >
      <div
        className="h-full bg-gradient-to-r from-blue-500 to-purple-500 transition-all duration-500"
        style={{ width: `${clamped}%` }}
      />
    </div>
  );
};
