// Independent reference for the Blood examples. A retry reuses the original
// command ID. An intentional second payment gets a fresh ID.
use std::collections::HashSet;
#[derive(Clone, Copy)]
enum Command {
    SetPaid(bool),
    Lunch,
}
use Command::*;
fn replay(events: &[(u32, Command)]) -> (bool, i64, i64) {
    let mut seen = HashSet::new();
    let mut paid = false;
    let mut spending = 715100;
    for &(id, command) in events {
        if !seen.insert(id) {
            continue;
        }
        match command {
            SetPaid(value) => paid = value,
            Lunch => spending -= 18000,
        }
    }
    (paid, if paid { 0 } else { 250000 }, spending)
}
const PAY: (u32, Command) = (1, SetPaid(true));
const UNDO: (u32, Command) = (2, SetPaid(false));
#[test]
fn retry_after_pay() {
    assert_eq!(replay(&[PAY, PAY]), (true, 0, 715100));
}
#[test]
fn retry_after_undo() {
    assert_eq!(replay(&[PAY, UNDO, PAY]), (false, 250000, 715100));
}
#[test]
fn fresh_payment_after_undo() {
    assert_eq!(replay(&[PAY, UNDO, (3, SetPaid(true))]), (true, 0, 715100));
}
#[test]
fn only_lunch_changes_spending() {
    assert_eq!(
        replay(&[PAY, (3, Lunch), UNDO, PAY]),
        (false, 250000, 697100)
    );
}
