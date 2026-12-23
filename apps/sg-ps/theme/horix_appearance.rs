//! HORIX: the Appearance rows of Preferences › Interface: Appearance Mode, the Light and Dark Theme
//! chips and Size, over the preferences the theme menu (`appearance::theme_menu`) edits too. The
//! framework's `AppearancePage` is not used: it lists the framework's built-in themes by their suite
//! names, without HORIX's, and shows Contrast and Motion rows whose choice is never saved.

use craft::theme::variant::Tone;
use craft::theme::{ModeChoice, Size, ThemeDef, ThemeId};
use craft::theme_store::SelectionChange;
use craft::theme_store::ui::{AppearanceWords, ThemeChip};
use craft::ui::choice::RadioGroup;
use craft::ui::contract::{Bind, Entry, Props as _, Show as _, ShowContainer as _};
use craft::ui::display::Text;
use craft::ui::form::Field;
use craft::ui::layout_components::Row;
use craft::ui::menu::Menu;
use craft::ui::pickers::Select;
use craft::ui::runtime::env::{Env, Label};
use craft::ui::style::TypeRole;

use crate::theme::AppTheme;

/// Shows the rows and edits `choice`; the theme whose favourite star was toggled this pass.
pub(super) fn rows(ui: &mut egui::Ui, choice: &mut SelectionChange, favorites: &[ThemeId], system_dark: bool) -> Option<ThemeId> {
    let words = Env::of(ui).words::<AppearanceWords>();
    let mode = choice.mode.unwrap_or(ModeChoice::System);
    let modes = [
        Entry::new(ModeChoice::System, words.mode_system.clone()),
        Entry::new(ModeChoice::Dark, words.mode_dark.clone()),
        Entry::new(ModeChoice::Light, words.mode_light.clone()),
    ];
    if let Some(mode) = pick(ui, &words.mode, "mode", mode, &modes) {
        choice.mode = Some(mode);
    }
    let dark_active = match mode {
        ModeChoice::Light => false,
        ModeChoice::Dark => true,
        ModeChoice::System => system_dark,
    };
    let mut toggled = None;
    for dark in [false, true] {
        let title = if dark { &words.dark_theme } else { &words.light_theme };
        let chosen = if dark { &mut choice.theme_dark } else { &mut choice.theme_light };
        toggled = toggled.or(chips(ui, &words, title, dark, dark == dark_active, chosen, favorites));
    }
    let sizes = [Entry::new(Size::Compact, words.compact.clone()), Entry::new(Size::Comfortable, words.comfortable.clone())];
    if let Some(size) = pick(ui, &words.size, "size", choice.size.unwrap_or_default(), &sizes) {
        choice.size = Some(size);
    }
    toggled
}

/// One row of theme chips, after the framework page's: a radio group, "Active" after the row the
/// app shows now, and the favourite star of each chip (its context menu has it for the keyboard).
fn chips(
    ui: &mut egui::Ui,
    words: &AppearanceWords,
    title: &Label,
    dark: bool,
    active: bool,
    chosen: &mut Option<ThemeId>,
    favorites: &[ThemeId],
) -> Option<ThemeId> {
    let mut toggled = None;
    let current = chosen.clone();
    Field::new(title.clone()).id_salt(("chips", dark)).show(ui, |ui, _| {
        let group = RadioGroup::new(title.clone(), Bind::given(current.clone())).id_salt("group").show(ui, |ui, _| {
            Row::new().wrap(true).show(ui, |ui, _| {
                for theme in themes(dark) {
                    let favorite = favorites.contains(&theme.id);
                    let chip = ThemeChip::new(&theme, dark).favorite(favorite).id_salt(theme.id.as_str()).show(ui);
                    if chip.favorite_clicked {
                        toggled = Some(theme.id.clone());
                    }
                    let action = if favorite { &words.remove_favorite } else { &words.add_favorite };
                    let entries = [Entry::new((), action.clone())];
                    if Menu::context(action.clone(), &chip.response).id_salt(("menu", theme.id.as_str())).pick(ui, &entries).picked.is_some() {
                        toggled = Some(theme.id.clone());
                    }
                }
                if active {
                    Text::new(words.active.clone()).role(TypeRole::Caption).tone(Tone::Accent).show(ui);
                }
            });
        });
        if let Some(Some(id)) = group.output.value()
            && Some(id) != current.as_ref()
        {
            *chosen = Some(id.clone());
        }
    });
    toggled
}

/// The themes of the row, as the theme menu lists them, under the names it gives them.
fn themes(dark: bool) -> Vec<ThemeDef> {
    let row = if dark { AppTheme::dark_row() } else { AppTheme::light_row() };
    row.iter()
        .filter_map(|theme| {
            let id = theme.id();
            let mut def = match theme.library() {
                Some(def) => (**def).clone(),
                None => craft::theme::builtins().iter().find(|def| def.id == *id)?.clone(),
            };
            if let Some(label) = AppTheme::palette_label(id.as_str(), dark) {
                def.name = crate::i18n::t(label).to_owned();
            }
            Some(def)
        })
        .collect()
}

/// A row of `label` and a select over `entries`; the option picked this pass.
fn pick<T: Copy + PartialEq + Send + Sync + std::fmt::Debug + 'static>(ui: &mut egui::Ui, label: &Label, key: &'static str, current: T, entries: &[Entry<T>]) -> Option<T>
where
    T: craft::behavior::Value,
{
    let mut picked = None;
    Field::new(label.clone()).id_salt(key).show(ui, |ui, _| {
        picked = Select::new(label.clone(), Bind::given(current), entries).id_salt(key).show(ui).value().copied();
    });
    picked
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn every_offered_theme_has_a_chip_under_the_name_the_menu_gives_it() {
        let names: Vec<String> = themes(true).into_iter().map(|t| t.name).collect();
        assert_eq!(names.first().map(String::as_str), Some("HORIX (Dark)"));
        assert_eq!(names.len(), AppTheme::dark_row().len());
        assert_eq!(themes(false).len(), AppTheme::light_row().len());
        assert!(names.iter().all(|n| !n.contains("ArtCraft") && !n.starts_with("Studio")), "{names:?}");
        assert_eq!(themes(true)[0].id, crate::theme::horix_def().id);
    }
}
