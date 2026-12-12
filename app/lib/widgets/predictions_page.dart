import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

import '../data/predictions_repository.dart';
import '../data/providers.dart';
import 'readable_list.dart';

/// A page built from the predictions file, with the loading, error and refresh
/// behaviour every such page shares.
class PredictionsPage extends ConsumerWidget {
  const PredictionsPage({
    super.key,
    required this.title,
    required this.children,
  });

  /// Gets null until the file has loaded.
  final String Function(LoadedPredictions? loaded) title;
  final List<Widget> Function(LoadedPredictions loaded) children;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final predictions = ref.watch(predictionsProvider);
    void reload() => ref.invalidate(predictionsProvider);
    return Scaffold(
      appBar: AppBar(
        title: Text(title(predictions.value)),
        actions: [
          IconButton(
            tooltip: 'Refresh',
            icon: const Icon(Icons.refresh),
            onPressed: predictions.isLoading ? null : reload,
          ),
        ],
      ),
      body: SafeArea(
        child: predictions.when(
          data: (loaded) => RefreshIndicator(
            onRefresh: () => ref.refresh(predictionsProvider.future),
            child: ReadableList(children: children(loaded)),
          ),
          loading: () => const Center(child: CircularProgressIndicator()),
          error: (_, _) => _LoadError(onRetry: reload),
        ),
      ),
    );
  }
}

class _LoadError extends StatelessWidget {
  const _LoadError({required this.onRetry});

  final VoidCallback onRetry;

  @override
  Widget build(BuildContext context) => Center(
    child: Padding(
      padding: const EdgeInsets.all(24),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          const Text("Predictions couldn't be loaded."),
          const SizedBox(height: 16),
          FilledButton(onPressed: onRetry, child: const Text('Try again')),
        ],
      ),
    ),
  );
}
