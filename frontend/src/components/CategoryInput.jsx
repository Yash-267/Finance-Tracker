import { categoryRules } from "../categories";

function isOneEditAway(value, category) {
  const firstDifference = value.split("").findIndex((letter, index) => letter !== category[index]);
  const index = firstDifference === -1 ? value.length : firstDifference;

  if (value.length === category.length) {
    return value !== category && value.slice(index + 1) === category.slice(index + 1);
  }
  if (value.length === category.length + 1) {
    return value.slice(index + 1) === category.slice(index);
  }
  return value.length + 1 === category.length && value.slice(index) === category.slice(index + 1);
}

export default function CategoryInput({ value, onChange, onBlur, className, required }) {
  const key = value.trim().toLowerCase();
  const correction = key && key !== "foof" && categoryRules.find(([category]) =>
    isOneEditAway(key, category.toLowerCase())
  )?.[0];

  return (
    <>
      <input
        className={className}
        aria-label="Category"
        placeholder="Category"
        required={required}
        maxLength={225}
        value={value}
        onChange={(event) => onChange(event.target.value)}
        onBlur={onBlur}
      />
      {correction && (
        <button type="button" onClick={() => onChange(correction)}>Use {correction}?</button>
      )}
    </>
  );
}
