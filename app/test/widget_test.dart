import 'package:flutter_test/flutter_test.dart';
import 'package:onioncheck_app/main.dart';

void main() {
  testWidgets('OnionCheckApp renders title and upload controls', (WidgetTester tester) async {
    await tester.pumpWidget(const OnionCheckApp());
    expect(find.text('OnionCheck'), findsOneWidget);
    expect(find.text('Upload Photo'), findsOneWidget);
    expect(find.text('Take Photo'), findsOneWidget);
  });
}
