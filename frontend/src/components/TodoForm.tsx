import { useState, type FormEvent } from "react";

const MAX_TITLE_LENGTH = 200;

interface TodoFormProps {
  onSubmit: (title: string) => Promise<void>;
  disabled?: boolean;
}

export function TodoForm({ onSubmit, disabled = false }: TodoFormProps) {
  const [title, setTitle] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [validationError, setValidationError] = useState<string | null>(null);

  const isBusy = submitting || disabled;

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const trimmed = title.trim();

    if (trimmed.length === 0) {
      setValidationError("Nhập nội dung công việc.");
      return;
    }
    if (trimmed.length > MAX_TITLE_LENGTH) {
      setValidationError(`Tối đa ${MAX_TITLE_LENGTH} ký tự.`);
      return;
    }

    setValidationError(null);
    setSubmitting(true);
    try {
      await onSubmit(trimmed);
      setTitle("");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <form className="todo-form" onSubmit={handleSubmit}>
      <div className="todo-form__field">
        <label className="todo-form__label" htmlFor="new-todo-title">
          Công việc mới
        </label>
        <input
          id="new-todo-title"
          className="todo-form__input"
          type="text"
          value={title}
          maxLength={MAX_TITLE_LENGTH}
          placeholder="Ví dụ: Mua sữa"
          autoComplete="off"
          disabled={isBusy}
          aria-invalid={validationError !== null}
          aria-describedby={validationError ? "new-todo-error" : undefined}
          onChange={(event) => {
            setTitle(event.target.value);
            if (validationError) setValidationError(null);
          }}
        />
      </div>

      <button className="todo-form__submit" type="submit" disabled={isBusy}>
        {submitting ? "Đang thêm…" : "Thêm"}
      </button>

      {validationError && (
        <p id="new-todo-error" className="todo-form__error" role="alert">
          {validationError}
        </p>
      )}
    </form>
  );
}
