import { Route, Routes, useLocation } from "react-router-dom";
import { MeProvider } from "./app/MeContext";
import { OPEN_ROUTES, ROUTES, isOpen } from "./app/routes";
import { Oops } from "./components/Oops";
import { Backdrop } from "./components/layout/Backdrop";
import { TapLayer } from "./components/layout/TapLayer";

export default function App() {
  const { pathname } = useLocation();
  if (isOpen(pathname)) {
    return (
      <>
        <Backdrop />
        <Routes>
          {OPEN_ROUTES.map(([path, Screen]) => <Route key={path} path={path} element={<Screen />} />)}
        </Routes>
        <TapLayer />
      </>
    );
  }
  return (
    <MeProvider>
      <Backdrop />
      <Routes>
        {ROUTES.map(([path, Screen]) => <Route key={path} path={path} element={<Screen />} />)}
        <Route path="*" element={<Oops message="없는 화면이에요." back="/" />} />
      </Routes>
      <TapLayer />
    </MeProvider>
  );
}
