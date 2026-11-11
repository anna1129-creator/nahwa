import AccountDeletePage from "../pages/AccountDeletePage";
import AddPage from "../pages/AddPage";
import AdminPage from "../pages/AdminPage";
import AlarmPage from "../pages/AlarmPage";
import ChatPage from "../pages/ChatPage";
import DeletePage from "../pages/DeletePage";
import EditPage from "../pages/EditPage";
import FortunePage from "../pages/FortunePage";
import GardenPage from "../pages/GardenPage";
import HomePage from "../pages/HomePage";
import ListPage from "../pages/ListPage";
import LoginPage from "../pages/LoginPage";
import PhotoPage from "../pages/PhotoPage";
import PrivacyPage from "../pages/PrivacyPage";
import QuizListPage from "../pages/QuizListPage";
import QuizPlayPage from "../pages/QuizPlayPage";
import QuizResultPage from "../pages/QuizResultPage";
import RoomPage from "../pages/RoomPage";
import StoryListPage from "../pages/StoryListPage";
import StoryPage from "../pages/StoryPage";
import WelcomePage from "../pages/WelcomePage";

// 주소 하나에 화면 하나. 서버(server/pages.py)의 SCREENS 에도 같은 주소가 있어야 새로 고쳐도 열린다

// 로그인하지 않아도 여는 화면 (나를 묻지 않는다)
export const OPEN_ROUTES = [
  ["/login", LoginPage],
  ["/privacy", PrivacyPage],
] as const;

// 로그인한 뒤의 화면
export const ROUTES = [
  ["/", HomePage],
  ["/list", ListPage],
  ["/add", AddPage],
  ["/edit/:id", EditPage],
  ["/delete/:id", DeletePage],
  ["/photo", PhotoPage],
  ["/chat", ChatPage],
  ["/alarm", AlarmPage],
  ["/fortune", FortunePage],
  ["/welcome", WelcomePage],
  ["/room", RoomPage],
  ["/garden", GardenPage],
  ["/story", StoryListPage],
  ["/story/:key", StoryPage],
  ["/quiz", QuizListPage],
  ["/quiz/:key", QuizPlayPage],
  ["/quiz/:key/result", QuizResultPage],
  ["/account/delete", AccountDeletePage],
  ["/admin", AdminPage],
] as const;

export const isOpen = (path: string) => OPEN_ROUTES.some(([open]) => open === path);
