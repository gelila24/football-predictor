import 'package:material_ui/material_ui.dart';

/// Colours for home / draw / away, the same everywhere in the app.
@immutable
class OutcomeColors extends ThemeExtension<OutcomeColors> {
  const OutcomeColors({
    required this.home,
    required this.draw,
    required this.away,
  });

  final Color home;
  final Color draw;
  final Color away;

  static const light = OutcomeColors(
    home: Color(0xFF1F5FBF),
    draw: Color(0xFF8A929C),
    away: Color(0xFFC75B12),
  );
  static const dark = OutcomeColors(
    home: Color(0xFF7FB0FF),
    draw: Color(0xFF7D858F),
    away: Color(0xFFF2995A),
  );

  @override
  OutcomeColors copyWith({Color? home, Color? draw, Color? away}) =>
      OutcomeColors(
        home: home ?? this.home,
        draw: draw ?? this.draw,
        away: away ?? this.away,
      );

  @override
  OutcomeColors lerp(OutcomeColors? other, double t) => other == null
      ? this
      : OutcomeColors(
          home: Color.lerp(home, other.home, t)!,
          draw: Color.lerp(draw, other.draw, t)!,
          away: Color.lerp(away, other.away, t)!,
        );
}

ThemeData appTheme(Brightness brightness) => ThemeData(
  colorScheme: ColorScheme.fromSeed(
    seedColor: const Color(0xFF1F5FBF),
    brightness: brightness,
    dynamicSchemeVariant: DynamicSchemeVariant.neutral,
  ),
  extensions: [
    brightness == Brightness.light ? OutcomeColors.light : OutcomeColors.dark,
  ],
);
