# Windows-Desktop (WinUI 3, WPF)

Ergänzt `SKILL.md` für .NET-Desktop-Apps. Projektregeln und bestehende Testprojekte gehen vor.

## Aufbau
- Logik in ViewModels und Services (MVVM, z. B. CommunityToolkit.Mvvm), Views ohne Logik; so ist fast alles ohne UI testbar.
- Je Ebene ein Testprojekt: `<App>.Tests` (Unit, Integration), `<App>.UITests` (E2E).

## Unit und Integration
- MSTest auf Microsoft.Testing.Platform; xUnit v3 nur, wenn das Projekt es schon nutzt.
- Code, der den UI-Thread braucht: bei WinUI 3 die MSTest-Test-App (WinUI in Desktop) mit `[UITestMethod]`, bei WPF Tests im STA-Thread. Sparsam, nur wo ein ViewModel-Test nicht reicht.
- Aufruf: `dotnet test --no-progress` (Microsoft.Testing.Platform zeigt grüne Tests nicht), gezielt mit `--filter`.

## E2E
- FlaUI mit UIA3 (Paket `FlaUI.UIA3`) in `<App>.UITests`: App starten, Elemente per `AutomationId`, nicht per Text oder Position. Jedes bediente Steuerelement bekommt eine `AutomationProperties.AutomationId`.
- Kein WinAppDriver (kaum noch gepflegt). Test-Gerät ist das Fenster in den Größen der Spec; Bedienen wie in `ux-review/references/windows.md`.
