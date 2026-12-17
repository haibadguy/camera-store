import React from "react";
import ReactDOM from "react-dom/client";
import App from "./App";
import { moLaiTuDau } from "./chung/dieuHuong";
import "@fontsource-variable/montserrat";
import "font-awesome/css/font-awesome.min.css";
import "./styles.css";
import GDTrangChu from "./view/GDTrangChu";

moLaiTuDau(<GDTrangChu />);

ReactDOM.createRoot(document.getElementById("root") as HTMLElement).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
);
