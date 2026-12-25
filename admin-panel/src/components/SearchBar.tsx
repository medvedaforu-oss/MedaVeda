type Props = {
  value: string;
  onChange: (value: string) => void;
  placeholder?: string;
};

export default function SearchBar({
  value,
  onChange,
  placeholder = "Search notes...",
}: Props) {
  const contextual = /^Search (orders|products|notes)$/.test(placeholder);
  const input = (
    <input aria-label={placeholder}
      type="text"
      placeholder={placeholder}
      value={value}
      onChange={(e) => onChange(e.target.value)}
      className={contextual
        ? "w-full min-h-11 rounded-lg border py-2 pl-4 pr-16 outline-none focus-visible:ring-2 focus-visible:ring-green-700"
        : "w-full md:w-80 border rounded-lg px-4 py-2 outline-none"}
    />
  );
  if (!contextual) return input;
  return (
    <div className="relative w-full min-w-0 md:w-80">
      {input}
      {value && (
        <button type="button" aria-label={`Clear ${placeholder.slice(7)} search`}
          className="absolute inset-y-0 right-0 min-w-14 px-2 text-sm font-medium text-green-800 underline"
          onClick={() => onChange("")}>Clear</button>
      )}
    </div>
  );
}
