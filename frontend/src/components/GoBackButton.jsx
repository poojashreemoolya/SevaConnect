
import { useNavigate } from "react-router-dom";

function GoBackButton({ fallback = "/services" }) {
  const navigate = useNavigate();

  function handleGoBack() {
    navigate(fallback);
  }

  return (
    <button
      type="button"
      onClick={handleGoBack}
      className="go-back-button"
    >
      &larr; Go Back
    </button>
  );
}

export default GoBackButton;
