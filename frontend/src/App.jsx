import { useState, useEffect } from "react";
import "./index.css";

const API_BASE = "http://127.0.0.1:8000";

const getStoredUser = () => {
  try {
    const storedUser = localStorage.getItem("user");
    return storedUser ? JSON.parse(storedUser) : null;
  } catch {
    localStorage.removeItem("user");
    return null;
  }
};

const getDefaultProfile = () => ({
  age: "",
  weight: "",
  height: "",
  goal: "Sağlıklı beslenmek",
  dietType: "Normal",
  allergies: "",
  bmi: 0,
  bmi_status: "Belirtilmedi",
});

function App() {
  const [token, setToken] = useState(() => localStorage.getItem("token"));
  const [user, setUser] = useState(() => getStoredUser());
  const userId = user?.id || null;

  const authHeader = token ? { Authorization: `Bearer ${token}` } : {};

  const [activePage, setActivePage] = useState("dashboard");
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [result, setResult] = useState(null);
  const [dietPlan, setDietPlan] = useState(null);
  const [shoppingList, setShoppingList] = useState(null);
  const [loading, setLoading] = useState(false);

  const [dailyCalories, setDailyCalories] = useState(0);
  const [dailyWater, setDailyWater] = useState(0);

  const [pastRecipes, setPastRecipes] = useState([]);
  const [selectedRecipe, setSelectedRecipe] = useState(null);

  const [profile, setProfile] = useState(getDefaultProfile());

  const resetUserScreenData = () => {
    setProfile(getDefaultProfile());
    setFile(null);
    setPreview(null);
    setResult(null);
    setDietPlan(null);
    setShoppingList(null);
    setDailyCalories(0);
    setDailyWater(0);
    setPastRecipes([]);
    setSelectedRecipe(null);
    setActivePage("dashboard");
  };

  const getWeekDates = () => {
    const current = new Date();
    const day = current.getDay();
    const distance = day === 0 ? -6 : 1 - day;
    const monday = new Date(current);
    monday.setDate(current.getDate() + distance);

    const days = [];

    for (let i = 0; i < 7; i++) {
      const nextDay = new Date(monday);
      nextDay.setDate(monday.getDate() + i);

      days.push({
        dayName: nextDay.toLocaleDateString("tr-TR", { weekday: "long" }),
        dateStr: nextDay.toLocaleDateString("tr-TR", {
          day: "numeric",
          month: "long",
        }),
      });
    }

    return days;
  };

  const weekDays = getWeekDates();

  useEffect(() => {
    if (!token || !userId) {
      resetUserScreenData();
      return;
    }

    let isCancelled = false;

    const loadUserData = async () => {
      resetUserScreenData();

      try {
        const profileRes = await fetch(`${API_BASE}/get-profile/${userId}`, {
          headers: authHeader,
        });

        if (isCancelled) return;

        if (profileRes.ok) {
          const data = await profileRes.json();

          setProfile({
            age: data.age || "",
            weight: data.weight || "",
            height: data.height || "",
            goal: data.goal || "Sağlıklı beslenmek",
            dietType: data.diet_type || "Normal",
            allergies: data.allergies || "",
            bmi: data.bmi || 0,
            bmi_status: data.bmi_status || "Belirtilmedi",
          });

          setDailyCalories(data.current_calories || 0);
          setDailyWater(data.current_water || 0);
        } else {
          setProfile(getDefaultProfile());
          setDailyCalories(0);
          setDailyWater(0);
        }

        const recipesRes = await fetch(`${API_BASE}/get-recipes/${userId}`, {
          headers: authHeader,
        });

        if (isCancelled) return;

        if (recipesRes.ok) {
          const recipesData = await recipesRes.json();

          if (Array.isArray(recipesData) && recipesData.length > 0) {
            setPastRecipes([...recipesData].reverse());
          } else {
            setPastRecipes([]);
          }
        } else {
          setPastRecipes([]);
        }

        const dietHistoryRes = await fetch(`${API_BASE}/diet-plans/history/${userId}`, {
          headers: authHeader,
        });

        if (isCancelled) return;

        if (dietHistoryRes.ok) {
          const dietHistoryData = await dietHistoryRes.json();

          if (Array.isArray(dietHistoryData) && dietHistoryData.length > 0) {
            const latestPlan = dietHistoryData[0];

            setDietPlan({
              diet_plan: latestPlan.plan_data,
              ingredients: latestPlan.ingredients_snapshot || [],
              profile: latestPlan.profile_snapshot || {},
              created_at: latestPlan.created_at,
              source: "history",
            });
          } else {
            setDietPlan(null);
          }
        } else {
          setDietPlan(null);
        }

        const shoppingHistoryRes = await fetch(`${API_BASE}/shopping-list/history/${userId}`, {
          headers: authHeader,
        });

        if (isCancelled) return;

        if (shoppingHistoryRes.ok) {
          const shoppingHistoryData = await shoppingHistoryRes.json();

          if (Array.isArray(shoppingHistoryData) && shoppingHistoryData.length > 0) {
            const latestShoppingList = shoppingHistoryData[0];
            setShoppingList(latestShoppingList.list_data || null);
          } else {
            setShoppingList(null);
          }
        } else {
          setShoppingList(null);
        }
      } catch (error) {
        if (!isCancelled) {
          console.error("Veriler yüklenirken hata:", error);
          setPastRecipes([]);
          setDietPlan(null);
          setShoppingList(null);
        }
      }
    };

    loadUserData();

    return () => {
      isCancelled = true;
    };
  }, [userId, token]);

  const saveProfile = async () => {
    if (!userId) {
      alert("Lütfen önce giriş yapın.");
      return;
    }

    try {
      const response = await fetch(`${API_BASE}/save-profile/`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          ...authHeader,
        },
        body: JSON.stringify({
          user_id: userId,
          age: Number(profile.age),
          weight: Number(profile.weight),
          height: Number(profile.height),
          goal: profile.goal,
          diet_type: profile.dietType,
          allergies: profile.allergies,
        }),
      });

      if (response.ok) {
        const resData = await response.json();

        setProfile((prev) => ({
          ...prev,
          bmi: resData.bmi,
          bmi_status: resData.bmi_status,
        }));

        alert("Profil başarıyla veritabanına kaydedildi!");
      } else {
        alert("Profil kaydedilemedi. Lütfen alanları kontrol edin.");
      }
    } catch (error) {
      console.error(error);
      alert("Kayıt hatası!");
    }
  };

  const handleUpdateCalories = async (amount) => {
    if (!userId) return;

    try {
      const response = await fetch(`${API_BASE}/update-calories/`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          ...authHeader,
        },
        body: JSON.stringify({
          user_id: userId,
          calories: amount,
        }),
      });

      if (response.ok) {
        const data = await response.json();
        setDailyCalories(data.current_calories);
      } else {
        console.error("Kalori güncellenemedi:", await response.text());
      }
    } catch (err) {
      console.error("Kalori güncellenemedi:", err);
    }
  };

  const handleUpdateWater = async (amount) => {
    if (!userId) return;

    try {
      const response = await fetch(`${API_BASE}/update-water/`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          ...authHeader,
        },
        body: JSON.stringify({
          user_id: userId,
          water: amount,
        }),
      });

      if (response.ok) {
        const data = await response.json();
        setDailyWater(data.current_water);
      } else {
        console.error("Su güncellenemedi:", await response.text());
      }
    } catch (err) {
      console.error("Su güncellenemedi:", err);
    }
  };

  const handleFileChange = (e) => {
    const selected = e.target.files?.[0] || null;

    setFile(selected);
    setResult(null);
    setDietPlan(null);
    setShoppingList(null);

    if (selected) {
      setPreview(URL.createObjectURL(selected));
    } else {
      setPreview(null);
    }
  };

  const handleUpload = async () => {
    if (!file) {
      alert("Lütfen bir görsel seç.");
      return;
    }

    if (!userId) {
      alert("Lütfen önce giriş yapın.");
      return;
    }

    setLoading(true);

    try {
      const formData = new FormData();
      formData.append("file", file, file.name);
      formData.append("user_id", userId);

      const res = await fetch(`${API_BASE}/upload/`, {
        method: "POST",
        headers: authHeader,
        body: formData,
      });

      if (!res.ok) {
        const errorData = await res.json();
        console.error("Upload hatası:", errorData);
        alert(`Yükleme hatası (${res.status}).`);
        return;
      }

      const data = await res.json();
      setResult(data);

      if (data?.recipe) {
        const newRecipeItem = {
          id: data.id || Date.now().toString(),
          title: data.title || "Yapay Zeka Özel Tarifi",
          kcal: data.nutrition?.calories || "300-500 kcal",
          tag: "Yeni Tarif",
          ingredients: data.ingredients ? data.ingredients.join(", ") : "Malzemeler yüklenemedi",
          recipe_text: data.recipe,
        };

        setPastRecipes((prev) => [newRecipeItem, ...prev]);
        alert("Tarif başarıyla üretildi! 🍳");
      }

      setActivePage("assistant");
    } catch (error) {
      alert("Backend bağlantısında hata oluştu.");
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const handleGenerateDietPlan = async () => {
    const ingredientsForPlan = result?.ingredients || dietPlan?.ingredients || [];

    if (!ingredientsForPlan.length) {
      alert("Önce görsel yükleyip malzeme tespiti yapmalısın.");
      return;
    }

    setLoading(true);

    try {
      const allergiesArray =
        profile.allergies && typeof profile.allergies === "string"
          ? profile.allergies.split(",").map((item) => item.trim()).filter(Boolean)
          : Array.isArray(profile.allergies)
            ? profile.allergies
            : [];

      const res = await fetch(`${API_BASE}/diet-plan/`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          ...authHeader,
        },
        body: JSON.stringify({
          user_id: userId,
          ingredients: ingredientsForPlan,
          profile: {
            age: Number(profile.age) || 22,
            weight: Number(profile.weight) || 60,
            height: Number(profile.height) || 165,
            goal: profile.goal,
            diet_type: profile.dietType,
            allergies: allergiesArray,
          },
        }),
      });

      const data = await res.json();

      if (!res.ok) {
        console.error("Diyet planı hatası:", data);
        alert("Diyet planı oluşturulamadı. Gemini yoğunluğu/kotası nedeniyle daha sonra tekrar deneyebilirsin.");
        return;
      }

      setDietPlan(data);
      setActivePage("meal");
    } catch (error) {
      alert("Diyet planı oluşturulurken hata oluştu.");
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const handleGenerateShoppingList = async () => {
    const availableIngredients = result?.ingredients || dietPlan?.ingredients || [];
    const currentDietPlan = dietPlan?.diet_plan || null;

    if (!availableIngredients.length && !currentDietPlan) {
      alert("Önce görsel yükleyip malzeme tespiti yapmalı veya haftalık plan oluşturmalısın.");
      return;
    }

    setLoading(true);

    try {
      const res = await fetch(`${API_BASE}/shopping-list/`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          ...authHeader,
        },
        body: JSON.stringify({
          user_id: userId,
          ingredients: availableIngredients,
          diet_plan: currentDietPlan,
        }),
      });

      const data = await res.json();

      if (!res.ok) {
        console.error("Alışveriş listesi hatası:", data);
        alert("Alışveriş listesi oluşturulurken hata oluştu.");
        return;
      }

      setShoppingList(data);
      setActivePage("shopping");
    } catch (error) {
      alert("Alışveriş listesi oluşturulurken hata oluştu.");
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = () => {
    localStorage.removeItem("token");
    localStorage.removeItem("user");

    setToken(null);
    setUser(null);
    resetUserScreenData();
  };

  if (!token || !user) {
    return (
      <Auth
        onLogin={(loginData) => {
          localStorage.setItem("token", loginData.access_token);
          localStorage.setItem("user", JSON.stringify(loginData.user));

          resetUserScreenData();
          setToken(loginData.access_token);
          setUser(loginData.user);
        }}
      />
    );
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">🍽️</div>
          <div>
            <h2>Sous-Chef AI</h2>
            <p>Expert Kitchen Assistant</p>
          </div>
        </div>

        <nav className="nav">
          <button className={activePage === "dashboard" ? "active" : ""} onClick={() => setActivePage("dashboard")}>
            ▦ Dashboard
          </button>
          <button className={activePage === "assistant" ? "active" : ""} onClick={() => setActivePage("assistant")}>
            🤖 Recipe Assistant
          </button>
          <button className={activePage === "meal" ? "active" : ""} onClick={() => setActivePage("meal")}>
            📅 Meal Planner
          </button>
          <button className={activePage === "shopping" ? "active" : ""} onClick={() => setActivePage("shopping")}>
            🛒 Shopping List
          </button>
          <button className={activePage === "profile" ? "active" : ""} onClick={() => setActivePage("profile")}>
            👤 Profile
          </button>
        </nav>
      </aside>

      <main className="main">
        <header className="topbar">
          <div className="search">🔍 Search recipes, ingredients...</div>
          <button className="logout-btn" onClick={handleLogout}>
            Çıkış Yap ✕
          </button>
        </header>

        {activePage === "dashboard" && (
          <Dashboard
            calories={dailyCalories}
            handleUpdateCalories={handleUpdateCalories}
            water={dailyWater}
            handleUpdateWater={handleUpdateWater}
            profile={profile}
            setActivePage={setActivePage}
            pastRecipes={pastRecipes}
            onSelectRecipe={(recipe) => setSelectedRecipe(recipe)}
          />
        )}

        {activePage === "assistant" && (
          <RecipeAssistant
            file={file}
            preview={preview}
            result={result}
            loading={loading}
            onFileChange={handleFileChange}
            onUpload={handleUpload}
            onDietPlan={handleGenerateDietPlan}
            onShoppingList={handleGenerateShoppingList}
          />
        )}

        {activePage === "meal" && (
          <MealPlanner
            dietPlan={dietPlan}
            shoppingList={shoppingList}
            weekDays={weekDays}
            onDietPlan={handleGenerateDietPlan}
            onShoppingList={handleGenerateShoppingList}
            loading={loading}
          />
        )}

        {activePage === "shopping" && <ShoppingList shoppingList={shoppingList} />}

        {activePage === "profile" && (
          <Profile profile={profile} setProfile={setProfile} saveProfile={saveProfile} />
        )}
      </main>

      {selectedRecipe && (
        <div
          style={{
            position: "fixed",
            top: 0,
            left: 0,
            width: "100vw",
            height: "100vh",
            backgroundColor: "rgba(0, 0, 0, 0.4)",
            backdropFilter: "blur(4px)",
            display: "flex",
            justifyContent: "center",
            alignItems: "center",
            zIndex: 9999,
          }}
          onClick={() => setSelectedRecipe(null)}
        >
          <div
            style={{
              backgroundColor: "#ffffff",
              borderRadius: "24px",
              width: "90%",
              maxWidth: "550px",
              maxHeight: "80vh",
              overflowY: "auto",
              padding: "24px",
              position: "relative",
              boxShadow: "0 10px 25px rgba(0,0,0,0.1)",
              textAlign: "left",
            }}
            onClick={(e) => e.stopPropagation()}
          >
            <button
              onClick={() => setSelectedRecipe(null)}
              style={{
                position: "absolute",
                right: "16px",
                top: "16px",
                border: "none",
                backgroundColor: "#f2f4f6",
                borderRadius: "50%",
                width: "32px",
                height: "32px",
                cursor: "pointer",
                display: "grid",
                placeItems: "center",
                fontWeight: "bold",
              }}
            >
              ✕
            </button>

            <span className="tag" style={{ display: "inline-block", marginBottom: "8px" }}>
              {selectedRecipe.tag}
            </span>
            <h2 style={{ fontSize: "20px", fontWeight: "800", marginBottom: "12px", color: "#191c1e" }}>
              {selectedRecipe.title}
            </h2>
            <p style={{ fontWeight: "700", color: "#0f5238", marginBottom: "16px" }}>
              🔥 {selectedRecipe.kcal}
            </p>

            <hr style={{ border: "none", borderTop: "1px solid #eceef0", marginBottom: "16px" }} />

            <h4 style={{ fontWeight: "700", marginBottom: "6px", color: "#191c1e" }}>🥕 Malzemeler:</h4>
            <p
              style={{
                fontSize: "14px",
                color: "#404943",
                backgroundColor: "#f2f4f6",
                padding: "12px",
                borderRadius: "12px",
                marginBottom: "16px",
              }}
            >
              {selectedRecipe.ingredients}
            </p>

            <h4 style={{ fontWeight: "700", marginBottom: "6px", color: "#191c1e" }}>👩‍🍳 Hazırlanışı:</h4>
            <p style={{ fontSize: "14px", color: "#191c1e", lineHeight: "1.6", whiteSpace: "pre-line" }}>
              {selectedRecipe.recipe_text || "Bu tarif için detaylı yapılış adımları bulunamadı."}
            </p>
          </div>
        </div>
      )}
    </div>
  );
}

function Dashboard({
  calories,
  handleUpdateCalories,
  water,
  handleUpdateWater,
  profile,
  setActivePage,
  pastRecipes,
  onSelectRecipe,
}) {
  const [showAllRecipes, setShowAllRecipes] = useState(false);

  const getTargetCalorie = () => {
    if (profile.goal === "Kilo vermek") return 1800;
    if (profile.goal === "Kilo almak" || profile.goal === "Kas kazanmak") return 2600;
    return 2000;
  };

  const targetCalorie = getTargetCalorie();
  const targetWater = 2.5;
  const displayedRecipes = showAllRecipes ? pastRecipes : pastRecipes.slice(0, 3);

  return (
    <section className="page">
      <h1>Good morning, Chef.</h1>
      <p className="subtitle">Here is your culinary overview for today.</p>

      <div className="dashboard-grid">
        <div className="card nutrition-card">
          <h3>Daily Calorie Counter</h3>
          <div className="circle" style={{ fontSize: "22px" }}>
            {calories} / {targetCalorie} <br />
            <span style={{ fontSize: "12px" }}>kcal</span>
          </div>

          <div style={{ display: "flex", gap: "10px", marginTop: "15px" }}>
            <button className="outline-btn small" onClick={() => handleUpdateCalories(150)}>
              +150 kcal
            </button>
            <button className="outline-btn small" onClick={() => handleUpdateCalories(500)}>
              +500 kcal
            </button>
            <button className="outline-btn small" onClick={() => handleUpdateCalories(0)} style={{ borderColor: "#ff5c5c" }}>
              Sıfırla
            </button>
          </div>
        </div>

        <div className="card nutrition-card">
          <h3>Water Intake Tracker</h3>
          <div className="circle" style={{ borderColor: "#3498db", color: "#3498db", fontSize: "24px" }}>
            {Number(water || 0).toFixed(1)} / {targetWater} <br />
            <span style={{ fontSize: "12px" }}>Litre</span>
          </div>

          <div style={{ display: "flex", gap: "10px", marginTop: "15px" }}>
            <button className="outline-btn small" onClick={() => handleUpdateWater(0.25)}>
              +250 ml
            </button>
            <button className="outline-btn small" onClick={() => handleUpdateWater(0.5)}>
              +500 ml
            </button>
            <button className="outline-btn small" onClick={() => handleUpdateWater(0)} style={{ borderColor: "#ff5c5c" }}>
              Sıfırla
            </button>
          </div>
        </div>

        <div className="card scan-card" style={{ gridColumn: "span 2" }}>
          <h3>Ingredient Scan & AI Control</h3>
          <p>
            Kayıtlı Profil Hedefiniz: <strong>{profile.goal}</strong> | Diyet Tercihiniz:{" "}
            <strong>{profile.dietType}</strong>
          </p>
          <button className="primary-btn" onClick={() => setActivePage("assistant")}>
            Go to Recipe Assistant
          </button>
        </div>
      </div>

      <div style={{ marginTop: "30px" }}>
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            width: "100%",
            marginBottom: "20px",
          }}
        >
          <h2 style={{ margin: 0 }}>Today's Plan & Saved Recipes</h2>

          {pastRecipes.length > 3 && (
            <button
              className="outline-btn small"
              style={{
                fontWeight: "700",
                padding: "6px 14px",
                border: "2px solid #0f5238",
                color: "#0f5238",
                background: "transparent",
                borderRadius: "8px",
                cursor: "pointer",
              }}
              onClick={() => setShowAllRecipes(!showAllRecipes)}
            >
              {showAllRecipes ? "Show Recent" : "View All"}
            </button>
          )}
        </div>

        {displayedRecipes.length > 0 ? (
          <div className="recipe-grid">
            {displayedRecipes.map((recipe) => (
              <div
                key={recipe.id}
                onClick={() => onSelectRecipe(recipe)}
                style={{ cursor: "pointer", transition: "transform 0.2s" }}
                onMouseEnter={(e) => (e.currentTarget.style.transform = "scale(1.02)")}
                onMouseLeave={(e) => (e.currentTarget.style.transform = "scale(1)")}
              >
                <RecipeCard
                  title={recipe.title}
                  kcal={recipe.kcal}
                  tag={recipe.tag}
                  ingredients={recipe.ingredients}
                />
              </div>
            ))}
          </div>
        ) : (
          <div className="card">
            <p className="muted">Bu kullanıcı için henüz kayıtlı tarif bulunmuyor.</p>
          </div>
        )}
      </div>
    </section>
  );
}

function RecipeAssistant({ preview, result, loading, onFileChange, onUpload, onDietPlan, onShoppingList }) {
  return (
    <section className="page">
      <h1>Recipe Assistant</h1>
      <p className="subtitle">Upload a photo of your fridge or pantry, and I’ll identify ingredients to create a meal plan.</p>

      <div className="assistant-grid">
        <div>
          <label className="upload-box">
            {preview ? (
              <img src={preview} alt="preview" />
            ) : (
              <div>
                <div className="camera-icon">📷</div>
                <strong>Tap to take photo or upload</strong>
                <p>Supports JPG, PNG, WEBP</p>
              </div>
            )}
            <input type="file" accept="image/*" onChange={onFileChange} />
          </label>

          <div className="card ingredients-card">
            <div className="card-head">
              <h2>Detected Ingredients</h2>
            </div>

            <div className="chips">
              {result?.ingredients?.length ? (
                result.ingredients.map((item, index) => (
                  <span className="chip" key={index}>
                    {item}
                  </span>
                ))
              ) : (
                <p className="muted">Henüz malzeme tespit edilmedi.</p>
              )}
            </div>

            <button className="primary-btn full" onClick={onUpload} disabled={loading}>
              {loading ? "Analyzing..." : "Generate Recipe"}
            </button>
          </div>
        </div>

        <div className="card result-card">
          <div className="recipe-image">{preview ? <img src={preview} alt="recipe" /> : <span>Recipe Preview</span>}</div>

          <h2>AI Generated Recipe</h2>

          {result ? (
            <>
              <div className="stats">
                <span>🔥 {result.nutrition?.calories || "300-500 kcal"}</span>
                <span>💪 {result.nutrition?.protein || "15-30 g protein"}</span>
              </div>

              <pre className="recipe-text">{result.recipe}</pre>

              <div className="action-row">
                <button className="outline-btn" onClick={onDietPlan}>
                  Weekly Plan
                </button>
                <button className="outline-btn" onClick={onShoppingList}>
                  Shopping List
                </button>
              </div>
            </>
          ) : (
            <p className="muted">Upload an image to generate a recipe.</p>
          )}
        </div>
      </div>
    </section>
  );
}

function MealPlanner({ dietPlan, shoppingList, onDietPlan, onShoppingList, loading, weekDays }) {
  const aiDays = dietPlan?.diet_plan?.week_plan || [];

  const displayDays = aiDays.length
    ? aiDays.map((item, index) => ({
        day: item.day,
        date: weekDays[index]?.dateStr || "",
        meals: [
          { type: "Kahvaltı", name: item.breakfast },
          { type: "Öğle yemeği", name: item.lunch, active: true },
          { type: "Akşam yemeği", name: item.dinner },
        ],
      }))
    : weekDays.map((wDay) => ({
        day: wDay.dayName,
        date: wDay.dateStr,
        meals: [
          { type: "Kahvaltı", name: "Henüz plan oluşturulmadı" },
          { type: "Öğle yemeği", name: "Henüz plan oluşturulmadı", active: true },
          { type: "Akşam yemeği", name: "Henüz plan oluşturulmadı" },
        ],
      }));

  const shoppingItems = shoppingList?.shopping_list || [];

  return (
    <section className="page meal-page">
      <div className="meal-header">
        <div>
          <h1>This Week's Plan</h1>
          <p className="subtitle">Dinamik tarihlerle güncel haftalık beslenme takvimi.</p>
        </div>

        <button className="primary-btn" onClick={onDietPlan} disabled={loading}>
          ✨ {loading ? "Generating..." : "Generate Weekly Plan"}
        </button>
      </div>

      <div className="meal-layout">
        <div className="week-board">
          {displayDays.map((day, index) => (
            <div className="day-card" key={index}>
              <div className="day-head">
                <strong>{day.day}</strong>
                <span style={{ fontSize: "12px", color: "#666" }}>{day.date}</span>
              </div>

              <div className="meal-slots">
                {day.meals.map((meal, i) => (
                  <div className={meal.active ? "meal-slot active" : "meal-slot"} key={i}>
                    <span>{meal.type}</span>
                    <p>{meal.name}</p>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>

        <aside className="shopping-panel">
          <div className="shopping-panel-head">
            <h2>🛍️ Shopping List</h2>
            <span>{shoppingItems.length} items</span>
          </div>

          <div className="shopping-check-list">
            {shoppingItems.length > 0 ? (
              shoppingItems.map((item, index) => (
                <label className="shopping-check-item" key={index}>
                  <input type="checkbox" defaultChecked={item.status === "evde var"} />
                  <span className={item.status === "evde var" ? "checked-text" : ""}>{item.item}</span>
                </label>
              ))
            ) : (
              <p className="muted">Henüz alışveriş listesi oluşturulmadı.</p>
            )}
          </div>

          <button className="outline-btn export-btn" onClick={onShoppingList}>
            📋 Export List
          </button>
        </aside>
      </div>
    </section>
  );
}

function ShoppingList({ shoppingList }) {
  return (
    <section className="page">
      <h1>Shopping List</h1>
      <p className="subtitle">Ingredients you have and items you may need.</p>

      <div className="card large-card">
        {shoppingList?.shopping_list?.length ? (
          <div className="shopping-list">
            {shoppingList.shopping_list.map((item, index) => (
              <div className="shopping-item" key={index}>
                <span>{item.item}</span>
                <strong className={item.status === "evde var" ? "have" : "need"}>{item.status}</strong>
              </div>
            ))}
          </div>
        ) : (
          <p className="muted">Henüz alışveriş listesi oluşturulmadı.</p>
        )}
      </div>
    </section>
  );
}

function Profile({ profile, setProfile, saveProfile }) {
  const update = (field, value) => {
    setProfile({ ...profile, [field]: value });
  };

  return (
    <section className="page">
      <h1>My Profile</h1>
      <p className="subtitle">Manage your dietary preferences and health goals.</p>

      <div className="profile-grid">
        <div className="card profile-form">
          <h2>Dietary Profile</h2>

          <label>Age</label>
          <input type="number" value={profile.age} onChange={(e) => update("age", e.target.value)} />

          <label>Weight (kg)</label>
          <input type="number" value={profile.weight} onChange={(e) => update("weight", e.target.value)} />

          <label>Height (cm)</label>
          <input type="number" value={profile.height} onChange={(e) => update("height", e.target.value)} />

          <label>Goal</label>
          <select value={profile.goal} onChange={(e) => update("goal", e.target.value)}>
            <option>Sağlıklı beslenmek</option>
            <option>Kilo vermek</option>
            <option>Kilo almak</option>
            <option>Kas kazanmak</option>
          </select>

          <label>Diet Type</label>
          <select value={profile.dietType} onChange={(e) => update("dietType", e.target.value)}>
            <option>Normal</option>
            <option>Vegetarian</option>
            <option>Vegan</option>
            <option>Gluten-Free</option>
            <option>Pescatarian</option>
          </select>

          <label>Allergies</label>
          <input
            placeholder="fıstık, süt, gluten..."
            value={profile.allergies}
            onChange={(e) => update("allergies", e.target.value)}
          />

          <button className="primary-btn" onClick={saveProfile} style={{ marginTop: "15px" }}>
            Save Profile
          </button>
        </div>

        <div className="card goals-card">
          <h2>AI & Health Metrics</h2>

          <div
            className="bmi-box"
            style={{
              background: "#eceef0",
              padding: "15px",
              borderRadius: "8px",
              marginBottom: "15px",
            }}
          >
            <p style={{ margin: 0, color: "#555", fontWeight: "600" }}>Vücut Kitle İndeksi (BMI):</p>
            <h2 style={{ margin: "5px 0 0 0", color: "#0f5238", fontSize: "28px" }}>
              {profile.bmi || "Hesaplanmadı"}
            </h2>
            <p style={{ margin: "5px 0 0 0", fontSize: "14px", fontWeight: "bold", color: "#333" }}>
              Durum:{" "}
              <span style={{ color: profile.bmi_status?.includes("İdeal") ? "#2d6a4f" : "#9d4300" }}>
                {profile.bmi_status || "Belirtilmedi"}
              </span>
            </p>
          </div>

          <p>🔥 Goal: {profile.goal}</p>
          <p>🥗 Diet: {profile.dietType}</p>
          <p>⚠️ Allergies: {profile.allergies || "Belirtilmedi"}</p>
        </div>
      </div>
    </section>
  );
}

function RecipeCard({ title, kcal, tag, ingredients }) {
  return (
    <div className="card mini-recipe" style={{ display: "flex", flexDirection: "column", height: "100%" }}>
      <div
        className="fake-food"
        style={{
          height: "120px",
          background: "linear-gradient(135deg, #e3ece6 0%, #f9e6d3 100%)",
          borderRadius: "12px",
          display: "grid",
          placeItems: "center",
          marginBottom: "10px",
        }}
      >
        <span style={{ fontSize: "36px" }}>🥑</span>
      </div>

      <span className="tag" style={{ alignSelf: "flex-start", marginBottom: "6px" }}>
        {tag}
      </span>

      <h3
        style={{
          fontSize: "15px",
          margin: "0 0 6px 0",
          fontWeight: "700",
          minHeight: "38px",
          textAlign: "left",
        }}
      >
        {title && title.length > 45 ? title.substring(0, 45) + "..." : title}
      </h3>

      {ingredients && (
        <p
          style={{
            fontSize: "12px",
            color: "#666",
            margin: "0 0 10px 0",
            display: "-webkit-box",
            WebkitLineClamp: 2,
            WebkitBoxOrient: "vertical",
            overflow: "hidden",
            lineHeight: "1.4",
            textAlign: "left",
          }}
        >
          {ingredients}
        </p>
      )}

      <p style={{ margin: "auto 0 0 0", fontWeight: "bold", fontSize: "14px", color: "#0f5238", textAlign: "left" }}>
        🔥 {kcal}
      </p>
    </div>
  );
}

function Auth({ onLogin }) {
  const [isLogin, setIsLogin] = useState(true);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();

    const endpoint = isLogin ? "/auth/login" : "/auth/register";

    try {
      const res = await fetch(`${API_BASE}${endpoint}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password }),
      });

      const data = await res.json();

      if (res.ok) {
        if (isLogin) {
          onLogin(data);
        } else {
          alert("Kayıt başarılı! Şimdi giriş yapabilirsiniz.");
          setIsLogin(true);
          setPassword("");
        }
      } else {
        alert(data.detail || "Bir hata oluştu");
      }
    } catch (err) {
      alert("Sunucuya bağlanılamadı.");
      console.error(err);
    }
  };

  return (
    <div className="new-auth-wrapper">
      <div className="new-auth-container">
        <div
          className="auth-image-side"
          style={{
            backgroundImage: `linear-gradient(rgba(15, 82, 56, 0.4), rgba(0, 0, 0, 0.6)), url(${
              isLogin ? "/login-bg.png" : "/register-bg.png"
            })`,
          }}
        >
          <div className="auth-image-text">
            <h2>{isLogin ? "Yeniden Hoş Geldiniz! 🍳" : "Mutfakta Yeni Bir Çağ! 🥑"}</h2>
            <p>
              {isLogin
                ? "Sous-Chef AI ile malzemelerini tara, sana en uygun, sağlıklı ve lezzetli diyet planına hemen kaldığın yerden devam et."
                : "Sağlık hedeflerinize ve damak tadınıza uygun, yapay zeka destekli kişiselleştirilmiş tarif dünyasına adım atın."}
            </p>
          </div>
        </div>

        <div className="auth-form-side">
          <div className="auth-form-header">
            <div className="auth-logo">🍽️</div>
            <h2>Sous-Chef AI</h2>
            <p className="auth-subtitle">{isLogin ? "Lütfen hesabınıza giriş yapın" : "Ücretsiz hesabınızı hemen oluşturun"}</p>
          </div>

          <form onSubmit={handleSubmit} className="modern-auth-form">
            <div className="input-group">
              <label>E-posta Adresi</label>
              <div className="input-wrapper">
                <span className="input-icon">✉️</span>
                <input
                  type="email"
                  placeholder="ornek@gmail.com"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  required
                />
              </div>
            </div>

            <div className="input-group">
              <label>Şifre</label>
              <div className="input-wrapper">
                <span className="input-icon">🔒</span>
                <input
                  type="password"
                  placeholder="En az 6 karakter"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required
                  minLength={6}
                />
              </div>
            </div>

            {isLogin && (
              <div className="form-options">
                <label className="remember-me">
                  <input type="checkbox" defaultChecked /> Beni Hatırla
                </label>
                <span className="forgot-password">Şifremi Unuttum</span>
              </div>
            )}

            <button type="submit" className="primary-btn full modern-submit-btn">
              {isLogin ? "Giriş Yap" : "Hesap Oluştur"}
            </button>
          </form>

          <div className="auth-footer">
            <p>
              {isLogin ? "Hesabınız yok mu?" : "Zaten üye misiniz?"}{" "}
              <strong
                onClick={() => {
                  setIsLogin(!isLogin);
                  setEmail("");
                  setPassword("");
                }}
              >
                {isLogin ? "Şimdi Kayıt Olun" : "Giriş Yapın"}
              </strong>
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;

