import { createRoot } from "react-dom/client";
import Research from "./Research";
import App from "./app";
createRoot(document.getElementById("root")!).render(
  location.search.includes("classic") ? <App /> : <Research />,
);
