import 'package:material_ui/material_ui.dart';

/// A scrolling page that keeps its content at a readable width on wide
/// screens, while the whole width still scrolls.
class ReadableList extends StatelessWidget {
  const ReadableList({super.key, required this.children});

  static const _maxWidth = 640.0;

  final List<Widget> children;

  @override
  Widget build(BuildContext context) => LayoutBuilder(
    builder: (context, constraints) {
      final side = ((constraints.maxWidth - _maxWidth) / 2).clamp(
        16.0,
        double.infinity,
      );
      return ListView(
        physics: const AlwaysScrollableScrollPhysics(),
        padding: EdgeInsets.fromLTRB(side, 4, side, 24),
        children: children,
      );
    },
  );
}
