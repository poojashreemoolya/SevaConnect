import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";

import { getServiceById } from "../services/api";
import GoBackButton from "../components/GoBackButton";

function ServiceDetails() {
  const { id } = useParams();

  const [service, setService] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let isActive = true;

    async function fetchService() {
      try {
        setLoading(true);
        setError("");

        const data = await getServiceById(id);

        if (isActive) {
          setService(data);
        }
      } catch (err) {
        if (isActive) {
          setError(
            err.message || "Unable to load service details."
          );
        }
      } finally {
        if (isActive) {
          setLoading(false);
        }
      }
    }

    fetchService();

    return () => {
      isActive = false;
    };
  }, [id]);

  return (
    <main className="service-details-page">

      <GoBackButton fallback="/services" />

      {loading && <p>Loading service details...</p>}

      {!loading && error && (
        <p role="alert">{error}</p>
      )}

      {!loading && !error && service && (
        <article className="service-details">

          <span>{service.category}</span>

          <h1>{service.name}</h1>

          <p>
            <strong>Description:</strong>
            <br />
            {service.description || "Not available"}
          </p>

          <p>
            <strong>Eligibility:</strong>
            <br />
            {service.eligibility || "Not available"}
          </p>

          <p>
            <strong>Application Mode:</strong>
            <br />
            {service.application_mode || "Not specified"}
          </p>

          <p>
            <strong>Department:</strong>
            <br />
            {service.department || "Not available"}
          </p>

          <h2>Required Documents</h2>

          {Array.isArray(service.required_documents) &&
          service.required_documents.length > 0 ? (
            <ul>
              {service.required_documents.map((doc, index) => (
                <li key={index}>{doc}</li>
              ))}
            </ul>
          ) : (
            <p>No document information available.</p>
          )}

          <h2>Application Steps</h2>

          {Array.isArray(service.application_steps) &&
          service.application_steps.length > 0 ? (
            <ol>
              {service.application_steps.map((step, index) => (
                <li key={index}>{step}</li>
              ))}
            </ol>
          ) : (
            <p>No application steps available.</p>
          )}

          {service.official_url && (
            <p>
              <a
                href={service.official_url}
                target="_blank"
                rel="noopener noreferrer"
              >
                Visit Official Website ↗
              </a>
            </p>
          )}

          {service.source_url && (
            <p>
              <a
                href={service.source_url}
                target="_blank"
                rel="noopener noreferrer"
              >
                View Information Source ↗
              </a>
            </p>
          )}

          <p>
            <strong>Last Verified:</strong>{" "}
            {service.last_verified || "Not available"}
          </p>

        </article>
      )}

    </main>
  );
}

export default ServiceDetails;